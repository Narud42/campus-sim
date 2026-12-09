import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from httpx import MockTransport, Response
from langchain_ollama import ChatOllama

from harness import Harness


class HarnessTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "tasks.sqlite3"
        self.harness = Harness(self.path)

    def test_persistent_approval_and_idempotent_resume(self):
        task = self.harness.run("Ticket VPN\nSymptôme: code 42")
        self.assertEqual(task["status"], "approval")
        self.assertFalse(any(event["event"] == "call" for event in task["trace"]))
        reopened = Harness(self.path)
        complete = reopened.run(task_id=task["id"], approved=True)
        self.assertEqual(complete["status"], "done")
        self.assertEqual(complete, reopened.run(task_id=task["id"], approved=True))

    def test_ambiguity_can_be_resolved_after_existing_symptom(self):
        task = self.harness.run("Panne VPN ou wifi\nSymptôme: code 42")
        resolved = self.harness.run(task_id=task["id"], clarification="Wi-Fi")
        self.assertEqual(resolved["status"], "done")
        self.assertEqual(resolved["result"]["source"], "WIFI-01")

    def test_total_budget_caps_retries(self):
        task = Harness(self.path, max_calls=2).run("Panne VPN\nSymptôme: code 42", fault="always")
        self.assertEqual(task["status"], "failed")
        self.assertEqual(sum(event["event"] == "call" for event in task["trace"]), 2)

    def test_invalid_model_output_never_calls_tools(self):
        task = Harness(self.path, route=lambda ctx: []).run("Procédure Wi-Fi")
        self.assertEqual(task["status"], "failed")
        self.assertFalse(any(event["event"] == "call" for event in task["trace"]))

    def test_secret_in_clarification_is_not_persisted(self):
        task = self.harness.run("Ticket VPN")
        blocked = self.harness.run(task_id=task["id"], clarification="secret=fictif")
        self.assertEqual(blocked["status"], "blocked")
        self.assertNotIn("fictif", str(self.harness.get(task["id"])))

    def test_ollama_receives_skill_and_resumes_with_the_saved_model(self):
        steps = iter([
            (["select_intent"], {"intent": "ticket"}),
            (["lookup"], {}),
            (["draft"], {}),
        ])

        def answer(request):
            payload = json.loads(request.content)
            names, arguments = next(steps)
            self.assertEqual(request.url.path, "/api/chat")
            self.assertEqual(payload["model"], "test-model")
            self.assertEqual([tool["function"]["name"] for tool in payload["tools"]], names)
            self.assertTrue(any('<skill name="campus-support"' in message.get("content", "")
                                for message in payload["messages"]))
            reply = {"model": payload["model"], "done": True, "message": {
                "role": "assistant", "content": "", "tool_calls": [
                    {"function": {"name": names[0], "arguments": arguments}},
                ],
            }}
            return Response(200, text=json.dumps(reply) + "\n")

        def local_model(**kwargs):
            return ChatOllama(**kwargs, sync_client_kwargs={"transport": MockTransport(answer)})

        with patch("support_agent.ChatOllama", side_effect=local_model):
            task = Harness(self.path, model="test-model").run("Ticket VPN\nSymptôme: code 42")
            self.assertEqual(task["status"], "approval")
            self.assertEqual(task["result"], {})
            complete = self.harness.run(task_id=task["id"], approved=True)

        self.assertEqual(complete["status"], "done")
        self.assertEqual(complete["result"]["ticket"], "Brouillon Campus-Sim | vpn | code 42")
        self.assertIsNone(next(steps, None))


if __name__ == "__main__":
    unittest.main()
