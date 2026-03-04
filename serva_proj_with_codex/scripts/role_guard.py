#!/usr/bin/env python3
"""Validate changed files against role execution boundaries."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


ROLE_ALLOWED_PREFIXES = {
    "solution_architect": [
        "ARCHITECTURE.md",
        "AGENTS.md",
        "PROMPTS.md",
        "EXECUTION_BOUNDARIES.md",
        "docs/",
    ],
    "de_generic": [
        "src/",
        "configs/generic/",
        "reports/profiling/",
        "data/cleaned/",
        "requirements.txt",
        "README.md",
        "scripts/",
        "docs/progress/",
        "state/agent_progress/",
    ],
    "de_domain": [
        "src/",
        "configs/domain/",
        "data/domain/",
        "docs/domain/",
        "scripts/",
        "docs/progress/",
        "state/agent_progress/",
    ],
    "analyst": [
        "data/analytics/",
        "reports/profiling/",
        "docs/",
        "scripts/",
        "docs/progress/",
        "state/agent_progress/",
    ],
    "business_consultant": [
        "docs/workshops/",
        "docs/decisions/",
        "docs/progress/",
        "state/agent_progress/",
    ],
    "migration_lead": [
        "docs/migration/",
        "docs/progress/",
        "state/agent_progress/",
    ],
}


def _git_changed_files(staged_only: bool) -> list[str]:
    cmd = ["git", "diff", "--name-only"]
    if staged_only:
        cmd.append("--cached")
    result = subprocess.run(cmd, check=True, capture_output=True, text=True)
    files = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    return sorted(set(files))


def _is_allowed(path: str, allowed_prefixes: list[str]) -> bool:
    normalized = path.replace("\\", "/")
    return any(normalized == prefix or normalized.startswith(prefix) for prefix in allowed_prefixes)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate role execution boundaries")
    parser.add_argument("--role", required=True, choices=sorted(ROLE_ALLOWED_PREFIXES.keys()))
    parser.add_argument("--staged-only", action="store_true", help="Validate only staged files")
    parser.add_argument("--files", nargs="*", default=[], help="Explicit file list (optional)")
    args = parser.parse_args()

    files = args.files or _git_changed_files(staged_only=args.staged_only)
    if not files:
        print("No changed files to validate.")
        return 0

    allowed = ROLE_ALLOWED_PREFIXES[args.role]
    violations = [path for path in files if not _is_allowed(path, allowed)]

    print(f"Role: {args.role}")
    print(f"Checked files: {len(files)}")

    if violations:
        print("Boundary violations detected:")
        for file in violations:
            print(f" - {file}")
        print("Allowed prefixes:")
        for prefix in allowed:
            print(f" - {prefix}")
        return 1

    print("Boundary check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
