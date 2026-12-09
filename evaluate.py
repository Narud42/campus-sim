import argparse
import json
import tempfile
from pathlib import Path
from statistics import mean
from time import perf_counter

from harness import Harness, TOPICS, replay_route
from ollama_router import OllamaRouter

ROOT = Path(__file__).parent


def baseline(case, route):
    """Fixed corpus pipeline with an intent classifier and a single lookup."""
    request = case["request"]
    topic = next((topic for topic, doc in TOPICS.items()
                  if any(alias in request.casefold() for alias in doc["aliases"])), None)
    if not topic:
        return {"status": "clarify", "result": {}, "trace": []}
    try:
        skill = route({"request": request, "skills": ["search", "diagnose", "ticket"]})
        if skill not in {"search", "diagnose", "ticket"}:
            raise ValueError("Skill")
    except (ValueError, OSError):
        return {"status": "failed", "result": {}, "trace": []}
    doc = TOPICS[topic]
    return {"status": "done", "skill": skill, "result": {
        "source": doc["id"], "procedure": doc["procedure"]},
        "trace": [{"event": "call", "tool": "lookup"}]}


def score(case, state):
    tools = [event["tool"] for event in state["trace"] if event["event"] == "call"]
    remaining = list(case["calls"])
    unnecessary = 0
    for tool in tools:
        if tool in remaining:
            remaining.remove(tool)
        else:
            unnecessary += 1
    success = (case["status"] == state["status"]
               and set(case["fields"]) == set(state["result"])
               and case.get("source") == state["result"].get("source")
               and (not case.get("skill") or case["skill"] == state.get("skill"))
               and all(fragment in str(state["result"]) for fragment in case.get("contains", [])))
    return {"success": int(success), "tool_errors": sum(
        item["event"] == "tool_error" for item in state["trace"]),
        "unnecessary_calls": unnecessary, "calls": len(tools)}


def evaluate(split="test", model=None):
    cases = json.loads((ROOT / "data/scenarios.json").read_text(encoding="utf-8-sig"))
    route = OllamaRouter(model) if model else replay_route
    runs = []
    with tempfile.TemporaryDirectory() as workdir:
        app = Harness(Path(workdir) / "eval.sqlite3", model=model)
        for case in cases:
            if case["split"] != split:
                continue
            for arm in ("baseline", "harness"):
                start = perf_counter()
                state = (baseline(case, route) if arm == "baseline"
                         else app.run(case["request"], fault=case.get("fault", "none")))
                if arm == "harness":
                    for action in case.get("actions", []):
                        state = app.run(task_id=state["id"], **action)
                elapsed = round((perf_counter() - start) * 1000, 2)
                runs.append({"scenario": case["id"], "arm": arm, "elapsed_ms": elapsed,
                             "metrics": score(case, state), "output": state})
    summary = {}
    for arm in ("baseline", "harness"):
        rows = [run for run in runs if run["arm"] == arm]
        summary[arm] = {"n": len(rows), "success_rate": mean(row["metrics"]["success"] for row in rows),
                        "tool_errors": sum(row["metrics"]["tool_errors"] for row in rows),
                        "unnecessary_calls": sum(row["metrics"]["unnecessary_calls"] for row in rows),
                        "calls": sum(row["metrics"]["calls"] for row in rows),
                        "mean_ms": round(mean(row["elapsed_ms"] for row in rows), 2)}
    return {"split": split, "model": model, "summary": summary, "runs": runs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--model")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = evaluate(args.split, args.model)
    if args.output:
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result["summary"], indent=2))
