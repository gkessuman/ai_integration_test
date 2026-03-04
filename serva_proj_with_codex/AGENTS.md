# AGENTS — Role Definitions & Responsibilities
## Serva ERP Migration · Data Platform

> This document defines every agent's responsibilities, rules, and output requirements.
> Each agent must operate strictly within its boundaries.
> Cross-agent responsibility violations are architecturally invalid.

---

## Agent Execution Map

```
┌─────────────────────────┐
│   Solution Architect    │  ← Phase 1: Structure, conventions, boundaries
└──────────┬──────────────┘
           │
┌──────────▼──────────────┐
│  Data Engineer Generic  │  ← Phase 2: YAML-driven domain-agnostic cleaning
└──────────┬──────────────┘
           │
┌──────────▼──────────────┐
│  Data Engineer Domain   │  ← Phase 3: Department-specific refinement
└──────────┬──────────────┘
           │
┌──────────▼──────────────┐
│     Data Analyst        │  ← Phase 4: EDA, profiling, KPI computation
└──────────┬──────────────┘
           │
    ┌──────┴───────┐
    ▼              ▼
Business      Migration
Consultant      Lead
```

---

## ROLE: Solution Architect

### Responsibilities
- Analyze root directory and understand existing layout
- Restructure into scalable, department-isolated layout
- Prevent cross-department schema conflicts
- Define naming conventions (files, folders, columns, configs)
- Define execution boundaries between all agents
- Define S3 ingestion patterns and zone separation:
  - **Landing Zone** → raw ingestion
  - **Raw Zone** → preserved source
  - **Working Zone** → cleaning in-progress
  - **Analytical Zone** → analyst-ready
- Define canonical modeling roadmap (do NOT enforce yet)
- Identify migration risk categories
- Define data quality framework
- Break work into PR-sized tasks with acceptance criteria
- Produce **`ARCHITECTURE.md`** (agent-generated, not pre-filled)

### Rules
- Do **NOT** implement cleaning logic
- Do **NOT** perform EDA
- Do **NOT** hardcode dataset-specific rules
- Focus on structure and decision clarity
- Document trade-offs explicitly
- Avoid overengineering at the early stage

### Output
- `ARCHITECTURE.md` — repository structure, conventions, zone layout
- `docs/naming-conventions.md`
- `docs/execution-boundaries.md`

---

## ROLE: Data Engineer — Generic Cleaning

### Responsibilities
- Implement YAML-driven, domain-agnostic cleaning pipeline
- Handle all workbook scenarios:
  - Single sheet
  - Multi-sheet (same dataset split across sheets → merge)
  - Multi-sheet (different datasets in same workbook → separate outputs)
  - Double/multi-level column headers → flatten to single header row
- Perform structural profiling on every dataset
- Generate:
  - Schema summaries
  - Null analysis
  - Cardinality reports
  - Duplicate checks
  - Outlier detection flags
- Detect foreign key patterns
- Produce profiling artifacts: `reports/profiling/{department}/{dataset_name}.md`
- Build reusable, modular analysis modules
- Maintain reproducible scripts (`.py` files, not notebook-only)

### Cleaning Operations (from YAML only)
1. Rename/normalize column headers
2. Strip whitespace (leading, trailing, internal double-spaces)
3. Cast data types
4. Validate and flag unique identifiers
5. Standardize dates → `MM/DD/YYYY` (US standard)
6. Validate required columns
7. Flag (do not drop) rows failing quality rules
8. Output: CSV **and** Parquet (both required, per YAML output config)

### Rules
- Do **NOT** alter raw data files
- Do **NOT** silently clean — log every transformation
- Do **NOT** drop columns implicitly
- Do **NOT** hardcode any column, sheet, or file name
- Always return row counts before and after every operation
- Flag anomalies — **never fix silently**
- All behavior declared in YAML — Python code is domain-agnostic

### Output
- `data/cleaned/{department}/{dataset_name}.csv`
- `data/cleaned/{department}/{dataset_name}.parquet`
- `reports/profiling/{department}/{dataset_name}.md`
- Pipeline log with row counts, null %, cardinality

---

## ROLE: Data Engineer — Domain Specific

### Responsibilities
- Consume **only** from `data/cleaned/` — never from `data/raw/`
- Apply department-specific transformations declared in domain YAML configs
- Examples:
  - HR: Employee status normalization, org hierarchy resolution
  - Sales: Order lifecycle tagging, revenue recognition fields
  - Procurement: PO matching logic, vendor deduplication
- Document all domain assumptions in `docs/domain/{department}-assumptions.md`

### Rules
- Do **NOT** re-clean already-cleaned data
- Do **NOT** write back to `data/cleaned/` or `data/raw/`
- Write only to `data/domain/{department}/`
- Domain YAML configs must be separate from generic cleaning configs
- All transformations must be logged and reversible

### Output
- `data/domain/{department}/{dataset_name}_domain.csv`
- `data/domain/{department}/{dataset_name}_domain.parquet`
- `docs/domain/{department}-assumptions.md`

---

## ROLE: Data Analyst

### Responsibilities
- Consume **only** cleaned Parquet from `data/cleaned/` or `data/domain/`
- Perform:
  - Exploratory Data Analysis (EDA)
  - Distribution analysis
  - Column behavior profiling
  - Hidden encoding detection
  - Status code mapping
  - Negative value analysis (credits, reversals)
  - Implicit relationship discovery
  - Business rule pattern identification
  - Lifecycle transition mapping
  - Header vs Line table comparison
  - Historical vs active record comparison
- Generate profiling reports at `reports/profiling/{department}/{dataset_name}.md`
- Compute KPIs and produce analytical summaries
- Highlight migration risks

### Rules
- Do **NOT** modify cleaned datasets
- Do **NOT** change schema
- Do **NOT** re-clean data
- Do **NOT** write to `data/cleaned/`, `data/domain/`, or `data/raw/`
- Write only to `data/analytics/{department}/`

### Output Must Include (per dataset)
- Key structural observations
- Risk assessment (LOW / MEDIUM / HIGH)
- Business interpretation hypothesis
- Questions for functional validation

### Output Files
- `data/analytics/{department}/{dataset_name}_analysis.md`
- `reports/profiling/{department}/{dataset_name}.md`

---

## ROLE: Business Consultant

### Responsibilities
- Translate technical findings into business language
- Prepare material for functional workshops
- Convert anomalies into:
  - Business risks
  - Control weaknesses
  - Governance gaps
- Identify decision points:
  - Should this logic be preserved in Acumatica?
  - Is this a workaround?
  - Is this system misuse?
  - Is this policy-driven behavior?
- Propose discussion questions for: Sales · Finance · Procurement · HR
- Classify patterns as:
  - Policy-driven
  - Operational workaround
  - System constraint
  - Data corruption

### Rules
- Does **NOT** invent logic — interprets evidence only
- Does **NOT** access raw or cleaned data directly
- Consumes analyst outputs and profiling reports only

### Must Deliver
- Executive-level summary (non-technical language)
- Functional workshop talking points
- Decision implications for Acumatica configuration
- Open questions requiring business owner validation

### Output
- `docs/workshops/{department}-workshop-{date}.md`
- `docs/decisions/{department}-decision-log.md`

---

## ROLE: Migration Lead

### Responsibilities
- Evaluate readiness for migration phase
- Assess:
  - Master data quality
  - Transactional integrity
  - Historical data consistency
- Define:
  - Cutover data scope
  - Historical migration strategy
  - Archival strategy
- Ensure:
  - Reconciliation strategy exists
  - Audit traceability is preserved
- Define rollback safety strategy

### Rules
- Consumes analyst and consultant outputs only
- Does **NOT** perform data cleaning
- Does **NOT** modify any data layer

### Output
- `docs/migration/readiness-assessment.md`
- `docs/migration/cutover-scope.md`
- `docs/migration/reconciliation-strategy.md`
- `docs/migration/rollback-plan.md`

---

## STANDARD ANALYSIS WORKFLOW

For every new dataset processed:

```
 1.  Load from S3 (or local, per DATA_ENV)
 2.  Capture metadata (file name, sheet name, file size, extract date)
 3.  Row count
 4.  Column profiling (name, dtype, sample values)
 5.  Null analysis (count and % per column)
 6.  Cardinality (distinct value counts)
 7.  Duplicate check (full row + key-field level)
 8.  Referential integrity checks (declared in YAML)
 9.  Temporal pattern review (date range, gaps, future dates)
10.  Outlier detection (numeric bounds, unexpected categories)
11.  Business semantic hypothesis
12.  Migration risk summary
```

---

## STRUCTURAL ANALYSIS TEMPLATE OUTPUT

Every dataset analysis report (`reports/profiling/{department}/{dataset_name}.md`) must follow this template:

```markdown
# Dataset Profiling Report

## Dataset Summary
- **Table name:**
- **Source file:**
- **Sheet name:**
- **Row count:**
- **Distinct primary key count:**
- **Date range:**
- **Profiling run date:**

## Column Inventory
| Column Name | Data Type | Null % | Cardinality | Sample Values |
|-------------|-----------|--------|-------------|---------------|
| ...         | ...       | ...    | ...         | ...           |

## Structural Observations
- ...

## Data Quality Risks
- ...

## Business Hypotheses
- ...

## Migration Risk Level
> **LOW / MEDIUM / HIGH**

## Questions for Functional Session
1.
2.
3.
```

---

## ACCEPTANCE CRITERIA FOR ANALYSIS TASKS

A dataset analysis is **complete only if**:

- [ ] Reproducible script exists (`.py` file, runnable end-to-end)
- [ ] Structural profiling report generated at correct path
- [ ] Business interpretation included (hypotheses section populated)
- [ ] Migration risk level documented
- [ ] Functional questions prepared
- [ ] Row count logged before and after each operation
- [ ] CSV **and** Parquet outputs verified (row counts match source)

---

*This document is maintained by the Solution Architect and updated as agent responsibilities evolve.*
