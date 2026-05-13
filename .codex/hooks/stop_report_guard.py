#!/usr/bin/env python3
"""Project-level Stop hook that requires a concise YAML stop report."""
from __future__ import annotations

import json
import re
import sys
from typing import Any

DONE_STATUS = "done"
STOP_DECISION = "stop"
CONTINUE_DECISION = "continue"


def main() -> int:
    payload = read_payload()
    if payload.get("hook_event_name") != "Stop":
        return emit({})
    message = str(payload.get("last_assistant_message") or "").strip()
    report = parse_stop_report(message)
    if not report:
        return block(required_report_prompt())
    decision = report.get("decision")
    statuses = report.get("statuses", [])
    if decision not in {STOP_DECISION, CONTINUE_DECISION}:
        return block("stop_report.decision должен быть `stop` или `continue`.")
    if not statuses:
        return block("stop_report.goals должен содержать хотя бы одну цель со status.")
    unfinished = [status for status in statuses if status != DONE_STATUS]
    if decision == STOP_DECISION and unfinished:
        return block("Остановка отклонена: не все цели завершены. Продолжай pending/blocked цели и снова выведи stop_report.")
    if decision == CONTINUE_DECISION:
        return block("Продолжай работу: stop_report.decision=continue означает, что текущие цели ещё требуют действий.")
    return emit({"systemMessage": "Stop report accepted."})


def read_payload() -> dict[str, Any]:
    raw = sys.stdin.read()
    if not raw.strip():
        return {}
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}


def parse_stop_report(message: str) -> dict[str, Any] | None:
    if not message.startswith("stop_report:"):
        return None
    decision = match_value(message, r"(?m)^\s+decision:\s*([A-Za-z_-]+)\s*$")
    statuses = [
        status.lower()
        for status in re.findall(r"(?m)^\s+status:\s*([A-Za-z_-]+)\s*$", message)
    ]
    return {"decision": decision.lower() if decision else "", "statuses": statuses}


def match_value(text: str, pattern: str) -> str:
    match = re.search(pattern, text)
    return match.group(1).strip() if match else ""


def required_report_prompt() -> str:
    return """Перед остановкой ответь только YAML без Markdown fences:

stop_report:
  decision: stop|continue
  goals:
    - id: <short_goal_id>
      status: done|pending|blocked
      evidence: <короткий факт или путь>
  result: <итоговое решение, если decision=stop>
  next: <следующее действие, если decision=continue>"""


def block(reason: str) -> int:
    return emit({"decision": "block", "reason": reason})


def emit(value: dict[str, Any]) -> int:
    if value:
        print(json.dumps(value, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
