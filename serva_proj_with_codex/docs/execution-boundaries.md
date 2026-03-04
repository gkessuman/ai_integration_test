# Execution Boundaries
## Serva ERP Migration Agent Contracts

## Golden Rule
Each agent reads upstream layers and writes only to its owned layer.
Cross-layer overwrites are not allowed.

## Read/Write Matrix
| Agent | Reads | Writes | Forbidden Targets |
|---|---|---|---|
| Solution Architect | repository docs and structure | `ARCHITECTURE.md`, `docs/*` | `data/*`, pipeline transformations |
| Data Engineer - Generic | `data/raw/*`, `configs/generic/*` | `data/cleaned/*`, `reports/profiling/*` | `data/domain/*`, `data/analytics/*` |
| Data Engineer - Domain | `data/cleaned/*`, `configs/domain/*` | `data/domain/*`, `docs/domain/*` | `data/raw/*`, `data/cleaned/*`, `data/analytics/*` |
| Data Analyst | `data/cleaned/*`, `data/domain/*` | `data/analytics/*`, `reports/profiling/*` | `data/raw/*`, schema mutation |
| Business Consultant | `reports/profiling/*`, analyst docs | `docs/workshops/*`, `docs/decisions/*` | any direct `data/*` access |
| Migration Lead | analyst and consultant outputs | `docs/migration/*` | any direct `data/*` access |
| Independent Assurance Reviewer | git diff, role outputs, reports/docs | `docs/audits/*`, `docs/progress/*`, `state/agent_progress/*` | modifying role-owned data layers |

## Data Layer Contracts
- `data/raw/`: immutable source; no agent edits.
- `data/cleaned/`: generic cleaned outputs only.
- `data/domain/`: department-specific enrichment only.
- `data/analytics/`: analytical artifacts only.

## Mandatory Controls
- No silent anomaly correction.
- No hardcoded dataset logic in generic cleaner.
- Row counts must be logged before/after each operation.
- CSV and Parquet outputs are both required where transformation occurs.
- Assumptions must be documented in Markdown outputs.

## Escalation Path
- If a downstream agent finds upstream quality issues:
  - Document issue in report.
  - Create a task back to owning upstream agent.
  - Do not patch data outside ownership boundaries.
