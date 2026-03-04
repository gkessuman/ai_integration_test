# Role Progress Tracking

Each role should update progress checkpoints so work can resume exactly from interruption points.

## Update Progress

```bash
venv/bin/python scripts/agent_progress.py \
  --role de_generic \
  --status in_progress \
  --step "build yaml for po_header_history" \
  --next-step "run quality gate after your approval" \
  --note "waiting for stakeholder verification"
```

This writes to:
- `state/agent_progress/{role}.json` (machine-readable checkpoint)
- `docs/progress/{role}.md` (human-readable log)

## Status Convention
- `started`
- `in_progress`
- `blocked`
- `resumed`
- `completed`

## Resume Rule
Before resuming, read the latest entry from both checkpoint files and continue from `next_step`.
