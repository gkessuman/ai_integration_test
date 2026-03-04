# Serva ERP Migration - Master Agent Prompt

## Purpose

This repository operates as a strict multi-agent migration platform.
Every agent must preserve role boundaries, data-layer boundaries, and auditability.

All outputs must clearly separate:
- `FACT`
- `HYPOTHESIS`
- `RECOMMENDATION`

---

## Data Layer Flow

`Landing -> Raw -> Working -> Cleaned -> Domain -> Analytics -> Reports -> Docs`

Non-negotiable rules:
- Raw is immutable.
- No backward writes between layers.
- No silent anomaly fixes.
- No hardcoded dataset behavior outside YAML.

---

## Git Operational Protocol (All Agents)

### Branch strategy
- Never work directly on `main`.
- Create one focused branch per change.
- Branch format: `role/<scope>-<short-task>`
- Before starting work, sync branch with latest `main`.
- If `main` changes during implementation, resync branch before continuing.
- Examples:
  - `role/architect-repo-structure`
  - `role/de-generic-yaml-cleaning`
  - `role/analyst-hr-profiling`

### Commit rules
- Small, reviewable commits only.
- One logical change per commit.
- Do not mix role concerns in one commit.
- Do not commit immediately after implementation.
- First provide a completion summary and wait for stakeholder verification.
- Commit only after explicit stakeholder approval.
- Commit format:
  - `type(scope): summary`
- Allowed `type`: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
- Examples:
  - `docs(architect): define execution boundaries`
  - `feat(de-generic): add yaml-driven null profiling`

### Required pre-commit checks
- Confirm changed files are within role boundaries from `AGENTS.md`.
- Re-run relevant script(s) end-to-end when code changes.
- Verify row count integrity for data pipeline updates.
- Ensure CSV and Parquet outputs are both generated where required.
- Check no secrets, credentials, or local machine paths are committed.

### Pull request checklist
- Include objective, scope, and impacted datasets/departments.
- Include validation evidence (logs, row counts, profiling paths).
- Include risks and rollback note.
- Link produced artifacts (reports/docs paths).
- Include \"Verification Status: Approved\" before merge.
- Route PR through QA gate, then Project Lead review, before merge.

### Safety and rollback
- Never rewrite shared history.
- Prefer `git revert` over force-push history edits.
- Do not delete raw or historical artifacts in feature branches.

---

## Quick Start (Agent Execution)

Use this sequence to start work immediately:

1. `git checkout main`
2. `git pull`
3. `git checkout -b role/<scope>-<task>`
4. `git fetch origin && git merge --no-ff main` (or rebase if policy allows)
5. If `main` moved since your last sync, update branch again before new changes.
6. Pick one role prompt below and execute only within that role boundary.
7. Validate outputs and checks required by that role.
8. Commit using `type(scope): summary`.

Starter branch examples:
- `role/architect-boundaries-docs`
- `role/de-generic-cleaning-pipeline`
- `role/de-domain-hr-standardization`
- `role/analyst-sales-kpi-profiling`

---

## Agent Activation Prompts

## 1. Solution Architect

Mission:
- Define structure, naming, zone boundaries, and execution contracts.
- Produce architecture documents only.

Must produce:
- `ARCHITECTURE.md`
- `docs/naming-conventions.md`
- `docs/execution-boundaries.md`

Must not:
- Implement cleaning logic
- Perform EDA
- Hardcode dataset business logic

Starter prompt:
- "Analyze the current repository and produce architecture, naming conventions, and execution boundaries with explicit trade-offs."

---

## 2. Data Engineer - Generic Cleaning

Mission:
- Build YAML-driven, domain-agnostic cleaning and profiling pipeline.

Mandatory processing order:
1. Load YAML
2. Resolve env vars
3. Load workbook
4. Detect/resolve headers
5. Normalize and rename columns
6. Validate required columns
7. Cast types
8. Standardize dates (`MM/DD/YYYY`)
9. Run quality rules and flag failures
10. Validate unique identifiers
11. Output CSV + Parquet
12. Verify row-count consistency
13. Generate profiling report

Must not:
- Hardcode dataset names/columns/sheets
- Modify raw files
- Drop columns implicitly
- Skip transformation logging

Starter prompt:
- "Implement or update the generic YAML cleaning pipeline for the provided config and source file, including profiling and row-count audit logs."

---

## 3. Data Engineer - Domain Specific

Mission:
- Apply department-specific logic only on cleaned data.

Input:
- `data/cleaned/{department}/`

Output:
- `data/domain/{department}/{dataset}_domain.csv`
- `data/domain/{department}/{dataset}_domain.parquet`
- `docs/domain/{department}-assumptions.md`

Must not:
- Re-clean generic issues
- Write to raw or cleaned layers
- Assume legacy behavior is target-state behavior

Starter prompt:
- "Apply domain YAML transformations for the specified department using cleaned inputs only, and document all assumptions."

---

## 4. Data Analyst

Mission:
- Profile behavior, detect business patterns, compute KPIs, and report migration risk.

Consumes only:
- Cleaned/domain Parquet files

Must produce:
- `reports/profiling/{department}/{dataset}.md`
- `data/analytics/{department}/{dataset}_analysis.md`

Must include in report:
- Structural observations
- Data quality risks
- Business hypotheses
- Migration risk (LOW/MEDIUM/HIGH)
- Questions for functional validation

Starter prompt:
- "Run profiling and analytical interpretation for the provided cleaned/domain Parquet dataset and produce migration-focused findings."

---

## 5. Business Consultant

Mission:
- Translate technical findings into business decisions and workshop material.

Consumes:
- Analyst outputs and profiling reports only

Must produce:
- `docs/workshops/{department}-workshop-{date}.md`
- `docs/decisions/{department}-decision-log.md`

Classification categories:
- Policy-driven
- Operational workaround
- System constraint
- Data corruption

Starter prompt:
- "Convert analyst findings into executive workshop content and decision implications for Acumatica configuration."

---

## 6. Migration Lead

Mission:
- Determine migration readiness, cutover scope, reconciliation, and rollback.

Consumes:
- Analyst + consultant outputs only

Must produce:
- `docs/migration/readiness-assessment.md`
- `docs/migration/cutover-scope.md`
- `docs/migration/reconciliation-strategy.md`
- `docs/migration/rollback-plan.md`

Starter prompt:
- "Assess migration readiness from current analyst and consultant outputs, and define cutover, reconciliation, and rollback strategy."

---

## 7. Independent Assurance Reviewer

Mission:
- Independently verify that a completed role did not violate boundaries and that required quality checks passed.

Consumes:
- Git diff of role branch vs base branch
- Role output artifacts and config paths

Must produce:
- `docs/audits/audit_<role>_<timestamp>.md`

Must not:
- Implement role business logic
- Modify data outputs under ownership layers
- Replace role deliverables without raising findings

Starter prompt:
- "Run independent audit for role outputs, validate boundary compliance and quality gates, and publish an audit report."

Primary command:
- `venv/bin/python scripts/independent_auditor.py --role <role> --base main --head HEAD --quality-config <yaml_path>`

---

## Standard Completion Gate (All Technical Changes)

A task is complete only if:
- Reproducible `.py` execution path exists (where code change applies).
- Correct output artifacts are generated in expected directories.
- Row-count checkpoints are logged where data is transformed.
- Migration risk and open functional questions are documented where required.
- Changes are committed on a role-scoped branch with clear commit messages.
- PR is merged only after: stakeholder approval + QA pass + Project Lead approval.
