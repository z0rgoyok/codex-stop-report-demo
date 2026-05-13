import importlib.util
import io
import json
import pathlib
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch


ROOT = pathlib.Path(__file__).resolve().parents[1]
HOOK_PATH = ROOT / ".codex" / "hooks" / "stop_report_guard.py"

spec = importlib.util.spec_from_file_location("stop_report_guard", HOOK_PATH)
guard = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(guard)


def run_hook(last_assistant_message):
    payload = {
        "hook_event_name": "Stop",
        "last_assistant_message": last_assistant_message,
    }
    stdin = io.StringIO(json.dumps(payload))
    stdout = io.StringIO()
    with patch("sys.stdin", stdin), redirect_stdout(stdout):
        exit_code = guard.main()
    return exit_code, json.loads(stdout.getvalue())


class StopReportGuardTest(unittest.TestCase):
    def test_accepts_done_stop_report(self):
        message = """stop_report:
  decision: stop
  goals:
    - id: demo
      status: done
      evidence: tests
  result: complete
  next: ""
"""

        exit_code, result = run_hook(message)

        self.assertEqual(exit_code, 0)
        self.assertEqual(result, {"systemMessage": "Stop report accepted."})

    def test_blocks_missing_report(self):
        exit_code, result = run_hook("Done.")

        self.assertEqual(exit_code, 0)
        self.assertEqual(result["decision"], "block")
        self.assertIn("Before stopping", result["reason"])

    def test_blocks_stop_with_pending_goal(self):
        message = """stop_report:
  decision: stop
  goals:
    - id: demo
      status: pending
      evidence: tests pending
  result: ""
  next: run tests
"""

        exit_code, result = run_hook(message)

        self.assertEqual(exit_code, 0)
        self.assertEqual(result["decision"], "block")
        self.assertIn("not all goals are complete", result["reason"])

    def test_blocks_continue_decision(self):
        message = """stop_report:
  decision: continue
  goals:
    - id: demo
      status: pending
      evidence: tests pending
  result: ""
  next: run tests
"""

        exit_code, result = run_hook(message)

        self.assertEqual(exit_code, 0)
        self.assertEqual(result["decision"], "block")
        self.assertIn("decision=continue", result["reason"])


if __name__ == "__main__":
    unittest.main()
