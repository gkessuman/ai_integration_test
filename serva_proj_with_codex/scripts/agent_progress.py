#!/usr/bin/env python3
"""Track, resume, and report role progress checkpoints."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT_STATE = Path("state/agent_progress")
ROOT_DOCS = Path("docs/progress")


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def state_path(role: str) -> Path:
    return ROOT_STATE / f"{role}.json"


def log_path(role: str) -> Path:
    return ROOT_DOCS / f"{role}.md"


def load_state(role: str) -> dict:
    path = state_path(role)
    if not path.exists():
        return {"role": role, "status": "not_started", "history": []}
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(role: str, state: dict) -> None:
    ROOT_STATE.mkdir(parents=True, exist_ok=True)
    state_path(role).write_text(json.dumps(state, indent=2), encoding="utf-8")


def append_log(role: str, entry: dict) -> None:
    ROOT_DOCS.mkdir(parents=True, exist_ok=True)
    path = log_path(role)
    if not path.exists():
        path.write_text(f"# Progress Log - {role}\n\n", encoding="utf-8")

    with path.open("a", encoding="utf-8") as fh:
        fh.write(f"## {entry['timestamp']}\n")
        fh.write(f"- Status: {entry['status']}\n")
        fh.write(f"- Step: {entry['step']}\n")
        fh.write(f"- Next: {entry['next_step']}\n")
        fh.write(f"- Note: {entry['note']}\n\n")


def update(role: str, status: str, step: str, next_step: str, note: str) -> None:
    state = load_state(role)
    entry = {
        "timestamp": utc_now(),
        "status": status,
        "step": step,
        "next_step": next_step,
        "note": note,
    }
    state["status"] = status
    state["last_step"] = step
    state["next_step"] = next_step
    state["updated_at"] = entry["timestamp"]
    state.setdefault("history", []).append(entry)

    save_state(role, state)
    append_log(role, entry)


def main() -> int:
    parser = argparse.ArgumentParser(description="Track role progress checkpoints")
    parser.add_argument("--role", required=True)
    parser.add_argument(
        "--status",
        required=True,
        choices=["started", "in_progress", "blocked", "resumed", "completed"],
    )
    parser.add_argument("--step", required=True)
    parser.add_argument("--next-step", required=True)
    parser.add_argument("--note", default="")
    args = parser.parse_args()

    update(args.role, args.status, args.step, args.next_step, args.note)
    print(f"Progress updated for role={args.role} status={args.status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
