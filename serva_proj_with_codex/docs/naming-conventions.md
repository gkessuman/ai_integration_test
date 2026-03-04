# Naming Conventions
## Serva ERP Migration Data Platform

## Objectives
- Keep naming deterministic and machine-friendly.
- Prevent cross-department collisions.
- Support auditable lineage from source to analytical outputs.

## Directory Names
- Lowercase only.
- Use singular logical layer names where possible.
- Department folders use canonical keys:
  - `hr`
  - `sales`
  - `procurement`
  - `finance`

## File Names
- Use lowercase snake_case.
- Avoid spaces and special characters.
- Source extracts:
  - `{source_system}_{entity}_{yyyymmdd}.xlsx`
- Generic cleaned outputs:
  - `{dataset_name}.csv`
  - `{dataset_name}.parquet`
- Domain outputs:
  - `{dataset_name}_domain.csv`
  - `{dataset_name}_domain.parquet`
- Profiling reports:
  - `{dataset_name}.md`

## YAML Config Names
- Generic config path:
  - `configs/generic/{department}/{dataset_name}.yaml`
- Domain config path:
  - `configs/domain/{department}/{dataset_name}.yaml`

## Column Naming (Post-Cleaning)
- Lowercase snake_case only.
- No leading/trailing underscores.
- No punctuation except `_`.
- Normalize repeated spaces to a single underscore.
- Acronyms are allowed if consistent (`po_id`, `gl_code`).

## Key Field Suffixes
- Primary key: `_id`
- Foreign key: `_id` referencing parent entity
- Datetime: `_at`
- Date only: `_date`
- Boolean flags: `is_` / `has_` prefix
- Amount fields: `_amount` (currency fields should include currency context)

## Report and Doc Names
- Execution boundaries:
  - `docs/execution-boundaries.md`
- Domain assumptions:
  - `docs/domain/{department}-assumptions.md`
- Migration docs:
  - `docs/migration/{topic}.md`

## Disallowed Patterns
- CamelCase column names after cleaning.
- Department-specific abbreviations without documentation.
- Ambiguous timestamp names (`date1`, `date2`).
- Temporary suffixes in committed outputs (`_new`, `_final`, `_v2`).

## Change Control
- Any naming standard change requires:
  - Update in this file.
  - Cross-reference update in `ARCHITECTURE.md`.
  - Explicit migration impact note in PR description.
