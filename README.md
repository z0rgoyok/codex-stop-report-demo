# Codex Stop Report Demo

Minimal demo repository for a Codex `Stop` hook that requires a structured YAML-like `stop_report` before the assistant can stop.

The idea is simple: every stop attempt must declare whether the agent is actually finished or must continue. If any goal is still `pending` or `blocked`, `decision: stop` is rejected.

## Files

- `.codex/hooks.json` registers the `Stop` hook.
- `.codex/hooks/stop_report_guard.py` validates the last assistant message.
- `tests/test_stop_report_guard.py` documents the expected behavior.

## Required Final Message

```yaml
stop_report:
  decision: stop
  goals:
    - id: demo
      status: done
      evidence: tests/test_stop_report_guard.py
  result: "All goals are complete"
  next: ""
```

Use `decision: continue` when the current work still has pending actions:

```yaml
stop_report:
  decision: continue
  goals:
    - id: demo
      status: pending
      evidence: "README drafted, tests pending"
  result: ""
  next: "Run tests and publish the repository"
```

## Run Tests

```bash
python3 -m unittest discover -s tests
```

## Hook Contract

The hook reads the Codex hook payload from `stdin`, checks `last_assistant_message`, and emits JSON back to Codex:

- valid finished report: `{"systemMessage": "Stop report accepted."}`
- missing or invalid report: `{"decision": "block", "reason": "..."}`
- `decision: continue`: block with an instruction to continue work

This makes the final answer an explicit delivery checkpoint instead of an accidental stop.
