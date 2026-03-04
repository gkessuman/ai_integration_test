#!/usr/bin/env python3
"""Independent post-execution auditor for role boundary and quality compliance."""

from __future__ import annotations

import argparse
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def run(cmd: list[str]) -> tuple[int, str, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def changed_files(base_ref: str, head_ref: str) -> list[str]:
    code, out, err = run(["git", "diff", "--name-only", f"{base_ref}...{head_ref}"])
    if code != 0:
        raise RuntimeError(f"Failed to get changed files: {err}")
    return [line.strip() for line in out.splitlines() if line.strip()]


def write_report(
    role: str,
    base_ref: str,
    head_ref: str,
    files: list[str],
    boundary_code: int,
    boundary_out: str,
    quality_results: list[tuple[str, int, str]],
) -> Path:
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    report_path = Path("docs/audits") / f"audit_{role}_{ts}.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = [
        "# Independent Audit Report",
        "",
        f"- Timestamp: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        f"- Role audited: `{role}`",
        f"- Diff range: `{base_ref}...{head_ref}`",
        f"- Changed files: {len(files)}",
        "",
        "## Boundary Check",
        "",
        f"- Status: {'PASS' if boundary_code == 0 else 'FAIL'}",
        "",
        "```text",
        boundary_out or "(no output)",
        "```",
        "",
        "## Quality Gate Checks",
        "",
    ]

    if not quality_results:
        lines.append("- No quality-gate configs provided.")
    else:
        for config, code, out in quality_results:
            lines.extend(
                [
                    f"### `{config}`",
                    f"- Status: {'PASS' if code == 0 else 'FAIL'}",
                    "```text",
                    out or "(no output)",
                    "```",
                    "",
                ]
            )

    overall_pass = boundary_code == 0 and all(code == 0 for _, code, _ in quality_results)
    lines.extend(
        [
            "## Overall Result",
            "",
            f"- {'PASS' if overall_pass else 'FAIL'}",
        ]
    )

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Run independent role audit")
    parser.add_argument("--role", required=True)
    parser.add_argument("--base", default="main", help="Base ref for diff")
    parser.add_argument("--head", default="HEAD", help="Head ref for diff")
    parser.add_argument(
        "--quality-config",
        action="append",
        default=[],
        help="YAML config path(s) to validate with quality gate",
    )
    args = parser.parse_args()

    files = changed_files(args.base, args.head)
    if not files:
        print("No changed files between refs. Audit skipped.")
        return 0

    boundary_cmd = ["venv/bin/python", "scripts/role_guard.py", "--role", args.role, "--files", *files]
    boundary_code, boundary_out, boundary_err = run(boundary_cmd)
    boundary_text = boundary_out + (f"\n{boundary_err}" if boundary_err else "")

    quality_results: list[tuple[str, int, str]] = []
    for cfg in args.quality_config:
        q_code, q_out, q_err = run(["venv/bin/python", "scripts/quality_gate.py", "--config", cfg])
        q_text = q_out + (f"\n{q_err}" if q_err else "")
        quality_results.append((cfg, q_code, q_text))

    report = write_report(
        role=args.role,
        base_ref=args.base,
        head_ref=args.head,
        files=files,
        boundary_code=boundary_code,
        boundary_out=boundary_text,
        quality_results=quality_results,
    )

    print(f"Audit report written: {report}")

    if boundary_code != 0 or any(code != 0 for _, code, _ in quality_results):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
