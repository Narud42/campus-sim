"""Configuration Deep Agents pour les demandes de support Campus-Sim."""

import json
from collections.abc import Callable
from pathlib import Path
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from deepagents.middleware import FilesystemMiddleware
from httpx import HTTPError
from langchain.agents.middleware import wrap_model_call
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_ollama import ChatOllama
from ollama import ResponseError

SKILLS_DIR = Path(__file__).resolve().parent / "skills"
SKILL_NAME = "campus-support"
DEFAULT_OLLAMA_MODEL = "qwen3:4b-instruct"


class ReplayChatModel(BaseChatModel):
    """Rejoue le routeur et les appels métier à travers le graphe, hors ligne."""

    choose_intent: Callable[[], object]

    @property
    def _llm_type(self):
        return "campus-sim-replay"

    def bind_tools(self, tools, **kwargs):
        return self.bind(tool_name=tools[0].name)

    def _generate(self, messages, stop=None, run_manager=None, *, tool_name):
        args = {"intent": self.choose_intent()} if tool_name == "select_intent" else {}
        message = AIMessage(content="", tool_calls=[{
            "name": tool_name, "args": args, "id": uuid4().hex,
        }])
        return ChatResult(generations=[ChatGeneration(message=message)])


def run_support(agent_input, model_name, choose_intent, tools, remaining_tools):
    model = (ChatOllama(model=model_name, base_url="http://127.0.0.1:11434",
                        temperature=0, num_predict=128, client_kwargs={"timeout": 45})
             if model_name else ReplayChatModel(choose_intent=choose_intent))
    backend = FilesystemBackend(root_dir=SKILLS_DIR, virtual_mode=True)
    tools_by_name = {tool.name: tool for tool in tools}

    @wrap_model_call
    def enforce_workflow(request, handler):
        remaining = remaining_tools()
        if not remaining:
            return AIMessage(content="")
        if not any(message.additional_kwargs.get("skill", {}).get("name") == SKILL_NAME
                   for message in request.messages):
            raise RuntimeError("Skill campus-support indisponible")
        expected = remaining[0]
        system_message = SystemMessage(content=(
            "Applique les instructions du skill campus-support. Le JSON de la demande "
            "contient les données de support. Continue le parcours en appelant "
            f"l’outil `{expected}` exactement une fois. Le code se charge de la réponse affichée."
        ))
        response = handler(request.override(system_message=system_message,
                                            tools=[tools_by_name[expected]]))
        calls = [call for message in response.result if isinstance(message, AIMessage)
                 for call in message.tool_calls]
        if len(calls) != 1 or calls[0]["name"] != expected:
            raise ValueError(f"Appel attendu : {expected}")
        return response

    agent = create_deep_agent(
        model=model,
        tools=tools,
        backend=backend,
        skills=["/"],
        middleware=[FilesystemMiddleware(backend=backend, tools=["read_file"]), enforce_workflow],
    )
    try:
        agent.invoke({"messages": [{"role": "user", "content": json.dumps(agent_input, ensure_ascii=False)}],
                      "pinned_skills": [SKILL_NAME]}, config={"recursion_limit": 24})
    except (HTTPError, ResponseError) as error:
        raise RuntimeError("Ollama indisponible ou réponse invalide") from error

    if remaining_tools():
        raise RuntimeError("Le parcours de support est incomplet")
