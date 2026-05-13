# Codex Stop Report Hook

Small Codex hook that makes the assistant report its work status before it stops.

It solves one problem: an agent can only finish when every goal is `done`. If anything is still `pending` or `blocked`, the hook tells Codex to continue.

## Install

Copy these files into your repo:

```text
.codex/hooks.json
.codex/hooks/stop_report_guard.py
```

Codex will run the hook on every `Stop` event.

## Final Answer Format

When the work is complete:

```yaml
stop_report:
  decision: stop
  goals:
    - id: demo
      status: done
      evidence: tests/test_stop_report_guard.py
  result: "Hook is installed and tested"
  next: ""
```

When more work remains:

```yaml
stop_report:
  decision: continue
  goals:
    - id: demo
      status: pending
      evidence: "Tests have not run yet"
  result: ""
  next: "Run tests and update the report"
```

## Rules

- `decision: stop` works only when all goals are `done`.
- `decision: continue` always blocks stopping and tells the agent to keep working.
- Missing `stop_report` blocks stopping.

## Test

```bash
python3 -m unittest discover -s tests
```
