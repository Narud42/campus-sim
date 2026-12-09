"""Contrats et workflow du support Campus-Sim."""
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

KB = json.loads((Path(__file__).parent / "data/kb.json").read_text(encoding="utf-8-sig"))
TOPICS = {entry["topic"]: entry for entry in KB}
SKILLS = {
    "search": ("lookup",),
    "diagnose": ("lookup", "diagnostic"),
    "ticket": ("lookup", "draft"),
}


def lookup(topic):
    return {"source": TOPICS[topic]["id"], "procedure": TOPICS[topic]["procedure"]}


def diagnostic(topic, symptom, fault, attempt):
    if fault == "always" or (fault == "once" and attempt == 1):
        raise TimeoutError("Diagnostic simulé indisponible")
    return {"finding": f"Symptôme déclaré sur {topic} : {symptom}. Vérifier la procédure citée."}


def draft(topic, symptom):
    return {"ticket": f"Brouillon Campus-Sim | {topic} | {symptom}"}


# Each registry entry declares required inputs and exact string output fields.
TOOLS = {
    "lookup": (lookup, {"topic": str}, {"source", "procedure"}),
    "diagnostic": (diagnostic, {"topic": str, "symptom": str, "fault": str, "attempt": int}, {"finding"}),
    "draft": (draft, {"topic": str, "symptom": str}, {"ticket"}),
}


def context(request, trace, budget):
    return {"request": request, "skills": list(SKILLS), "topics": list(TOPICS),
            "calls_remaining": budget - sum(event["event"] == "call" for event in trace)}


def replay_route(ctx):
    request = ctx["request"].casefold()
    if re.search(r"\b(ticket|incident)\b", request):
        return "ticket"
    if re.search(r"\b(panne|erreur|échoue|bloqué|déconnecte|diagnostic)\b", request):
        return "diagnose"
    return "search"


class Harness:
    def __init__(self, path="tasks.sqlite3", route=replay_route, max_calls=4, max_retries=1):
        if max_calls < 1 or max_retries < 0:
            raise ValueError("Limites invalides")
        self.path, self.route = path, route
        self.max_calls, self.max_retries = max_calls, max_retries
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, payload TEXT NOT NULL)")

    def get(self, task_id):
        with closing(sqlite3.connect(self.path)) as db, db:
            row = db.execute("SELECT payload FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            raise KeyError(task_id)
        return json.loads(row[0])

    def run(self, request="", *, task_id=None, clarification="", approved=None, fault="none"):
        with closing(sqlite3.connect(self.path, timeout=30)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if task_id:
                row = db.execute("SELECT payload FROM tasks WHERE id=?", (task_id,)).fetchone()
                if row is None:
                    raise KeyError(task_id)
                state = json.loads(row[0])
                if state["status"] not in {"clarify", "approval"}:
                    return state
                if state["status"] == "clarify" and clarification.strip():
                    state["request"] += "\n" + clarification.strip()
                    state["clarification"] = clarification.strip()
                elif state["status"] == "approval" and type(approved) is bool:
                    state["approved"] = approved
                else:
                    return state
            else:
                state = {"id": uuid4().hex, "request": request.strip(), "trace": [],
                         "approved": None, "fault": fault, "result": {},
                         "limits": {"calls": self.max_calls, "retries": self.max_retries}}
            state["status"], state["message"] = self.advance(state)
            state["trace"].append({"event": "state", "status": state["status"]})
            db.execute("INSERT OR REPLACE INTO tasks VALUES (?, ?)", (state["id"], json.dumps(state)))
            return state

    def advance(self, state):
        request = state["request"]
        trace = state["trace"]
        if len(request) > 800 or re.search(r"\b(password|mot de passe|token|secret)\s*[:=]", request, re.I):
            state["request"] = ""
            state.pop("clarification", None)
            return "blocked", "Retirez les secrets ou raccourcissez la demande."
        if state["approved"] is False:
            return "declined", "Brouillon annulé."
        symptoms = list(re.finditer(r"(?:symptôme|symptome)\s*:\s*([^\n]+)", request, re.I))
        subject = re.sub(r"(?:symptôme|symptome)\s*:[^\n]*", "", request, flags=re.I)
        clarification = re.sub(r"(?:symptôme|symptome)\s*:[^\n]*", "", state.get("clarification", ""), flags=re.I)

        def match_topics(text):
            return [entry["topic"] for entry in KB if any(
                re.search(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", text.casefold())
                for alias in entry["aliases"])]

        topics = match_topics(clarification) or match_topics(subject)
        if len(topics) != 1:
            return "clarify", "Précisez un seul équipement parmi Wi-Fi, VPN et imprimante."
        topic = topics[0]
        try:
            if "skill" not in state:
                skill = self.route(context(request, trace, state["limits"]["calls"]))
                if not isinstance(skill, str) or skill not in SKILLS:
                    raise ValueError("Compétence invalide")
                state["skill"] = skill
                trace.append({"event": "route", "skill": skill, "topic": topic})
            skill = state["skill"]
            symptom = symptoms[-1].group(1).strip() if symptoms else ""
            if skill in {"ticket", "diagnose"} and not symptom:
                return "clarify", "Ajoutez une ligne « Symptôme : … »."
            if skill == "ticket" and state["approved"] is None:
                return "approval", "Autorisez-vous la création du brouillon local ?"
            arguments = {"lookup": {"topic": topic}, "diagnostic": {
                "topic": topic, "symptom": symptom, "fault": state["fault"]},
                "draft": {"topic": topic, "symptom": symptom}}
            for tool in SKILLS[skill]:
                state["result"].update(self.call(state, tool, arguments[tool]))
            return "done", "Résultat validé."
        except (ValueError, RuntimeError, TimeoutError, OSError) as exc:
            trace.append({"event": "error", "kind": type(exc).__name__})
            return "failed", "Exécution interrompue. Consultez la trace."

    def call(self, state, name, args):
        fn, inputs, outputs = TOOLS[name]
        trace = state["trace"]
        for attempt in range(1, state["limits"]["retries"] + 2):
            if sum(item["event"] == "call" for item in trace) >= state["limits"]["calls"]:
                raise RuntimeError("Budget épuisé")
            values = dict(args, attempt=attempt) if name == "diagnostic" else args
            if (values.keys() != inputs.keys()
                    or any(type(values[key]) is not kind for key, kind in inputs.items())
                    or values["topic"] not in TOPICS
                    or ("symptom" in values and not values["symptom"].strip())
                    or ("fault" in values and values["fault"] not in {"none", "once", "always"})):
                raise ValueError("Entrée invalide")
            trace.append({"event": "call", "tool": name, "attempt": attempt})
            try:
                result = fn(**values)
            except TimeoutError:
                trace.append({"event": "tool_error", "tool": name, "attempt": attempt})
                if attempt > state["limits"]["retries"]:
                    raise
                continue
            if result.keys() != outputs or any(type(v) is not str or not v for v in result.values()):
                raise ValueError("Sortie invalide")
            if name == "lookup" and result["source"] != TOPICS[values["topic"]]["id"]:
                raise ValueError("Source invalide")
            trace.append({"event": "tool_result", "tool": name, "output": result})
            return result
