# Role Assurance Workflow

This workflow ensures no role violates execution boundaries and that data-quality gates are checked consistently.

## Model

- Execution roles complete implementation and submit outputs.
- Independent Assurance role runs checks after execution role finishes.
- Execution roles are not required to run assurance scripts directly.
- Execution roles must wait for stakeholder verification before committing.

## 0) Verification Hold (Mandatory)

Before any execution role commits:
- Provide a concise completion summary:
  - files created/updated
  - validation steps run
  - outputs generated
  - known issues/risks
- Pause and wait for explicit stakeholder approval.
- Only then commit and hand off to Independent Assurance.

## 1) Independent Audit Command

Run this after a role finishes:

```bash
venv/bin/python scripts/independent_auditor.py \
  --role de_generic \
  --base main \
  --head HEAD \
  --quality-config configs/generic/procurement/po_header_history_jde.yaml
```

This performs:
- Boundary check using changed files in `base...head`
- Quality gate check for each provided config
- Audit report generation under `docs/audits/`

## 2) Manual Boundary Check (Optional)

```bash
venv/bin/python scripts/role_guard.py --role de_generic
```

## 3) Script/Test Check (Execution Validation)

For Python changes:

```bash
venv/bin/python -m compileall src
```

For pipeline runs (after stakeholder approval):

```bash
venv/bin/python -m src.cleaning.cli --config <yaml_path>
```

## 4) Data-Quality Gate Check (Manual, Optional)

After a cleaning run:

```bash
venv/bin/python scripts/quality_gate.py --config <yaml_path>
```

Checks include:
- CSV output exists
- Parquet output exists
- Profiling report exists
- CSV/Parquet row-count equality
- Required YAML sections are present

## 5) Progress Checkpoint Update

```bash
venv/bin/python scripts/agent_progress.py \
  --role de_generic \
  --status completed \
  --step "quality gate verified" \
  --next-step "ready for review" \
  --note "all checks passed"
```

## 6) PR Evidence Requirements
- Boundary check output
- Test/script run output summary
- Quality gate result
- Independent audit report path in `docs/audits/`
- Progress checkpoint entry reference
