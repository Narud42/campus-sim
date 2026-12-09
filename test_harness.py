import tempfile
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
