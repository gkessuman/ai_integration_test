# ARCHITECTURE.md
## Serva ERP Migration — Repository & Data Platform Architecture

> **This document is generated and owned by the Solution Architect agent.**
> It is a living document — updated as the platform evolves.
> Sections marked `[TO BE COMPLETED BY ARCHITECT]` must be filled by the Solution Architect agent
> after analyzing the actual repository and confirmed department list.

---

## 1. Repository Structure

```
serva-erp-migration/
│
├── CODEX.md                        # Master execution directive (non-negotiable)
├── AGENTS.md                       # Agent roles, responsibilities, boundaries
├── PROMPTS.md                      # Agent activation prompt library
├── ARCHITECTURE.md                 # This file (Solution Architect output)
│
├── configs/                        # All YAML configuration files
│   ├── generic/                    # Generic cleaning configs (one per dataset)
│   │   ├── hr/
│   │   │   └── employees.yaml
│   │   ├── sales/
│   │   │   └── orders.yaml
│   │   └── procurement/
│   │       └── purchase_orders.yaml
│   └── domain/                     # Domain-specific cleaning configs
│       ├── hr/
│       ├── sales/
│       └── procurement/
│
├── data/
│   ├── raw/                        # READ ONLY — untouched source extracts
│   │   ├── hr/
│   │   ├── sales/
│   │   ├── procurement/
│   │   └── finance/
│   ├── cleaned/                    # Generic cleaning outputs (CSV + Parquet)
│   │   ├── hr/
│   │   ├── sales/
│   │   ├── procurement/
│   │   └── finance/
│   ├── domain/                     # Department-specific refinements
│   │   ├── hr/
│   │   ├── sales/
│   │   ├── procurement/
│   │   └── finance/
│   └── analytics/                  # Analyst outputs
│       ├── hr/
│       ├── sales/
│       ├── procurement/
│       └── finance/
│
├── src/
│   ├── ingestion/                  # S3 / local IO readers
│   │   ├── __init__.py
│   │   ├── s3_reader.py
│   │   └── local_reader.py
│   ├── cleaning/                   # Generic cleaning pipeline
│   │   ├── __init__.py
│   │   ├── pipeline.py             # Main orchestrator
│   │   ├── header_handler.py       # Single / multi / double header logic
│   │   ├── column_normalizer.py    # Whitespace, snake_case, renames
│   │   ├── type_caster.py          # YAML-declared type casting
│   │   ├── date_standardizer.py    # → MM/DD/YYYY
│   │   ├── validator.py            # Required columns, unique ID, row counts
│   │   └── writer.py               # CSV + Parquet output with verification
│   ├── profiling/                  # Structural profiling module
│   │   ├── __init__.py
│   │   ├── profiler.py             # Core profiling logic
│   │   └── report_generator.py    # Markdown report builder
│   └── utils/
│       ├── __init__.py
│       ├── config_loader.py        # YAML loader with env var resolution
│       └── logger.py               # Structured logging setup
│
├── reports/
│   └── profiling/                  # Auto-generated profiling reports
│       ├── hr/
│       ├── sales/
│       ├── procurement/
│       └── finance/
│
├── docs/
│   ├── naming-conventions.md
│   ├── execution-boundaries.md
│   ├── domain/                     # Domain assumption logs
│   ├── workshops/                  # Business Consultant workshop prep
│   ├── decisions/                  # Decision logs
│   └── migration/                  # Migration Lead outputs
│
├── tests/
│   ├── unit/
│   └── integration/
│
├── .env.example                    # Environment variable template (no secrets)
├── requirements.txt
└── README.md
```

---

## 2. S3 Zone Separation

| Zone | S3 Prefix | Purpose | Write Access |
|------|-----------|---------|--------------|
| Landing | `s3://{bucket}/landing/` | Raw file drop (Excel, CSV) | Ingestion only |
| Raw | `s3://{bucket}/raw/` | Preserved source copy | Ingestion only |
| Working | `s3://{bucket}/working/` | Cleaning in-progress | DE Generic Agent |
| Cleaned | `s3://{bucket}/cleaned/` | Generic cleaning outputs | DE Generic Agent |
| Domain | `s3://{bucket}/domain/` | Dept-specific refinements | DE Domain Agent |
| Analytics | `s3://{bucket}/analytics/` | Analyst-ready outputs | Analyst Agent |

> **Landing → Raw is a copy-on-ingest operation. Raw is never modified.**

---

## 3. Naming Conventions

### Files
- Source extracts: `{source_system}_{entity}_{YYYYMMDD}.xlsx`
- Cleaned output: `{department}_{dataset_name}_cleaned.csv` / `.parquet`
- Domain output: `{department}_{dataset_name}_domain.csv` / `.parquet`
- Configs: `{dataset_name}.yaml`
- Reports: `{dataset_name}_profile_{YYYYMMDD}.md`

### Columns (post-cleaning)
- `snake_case`
- All lowercase
- No special characters except `_`
- No leading/trailing underscores
- Abbreviations acceptable if declared in `docs/naming-conventions.md`

### Departments
`[TO BE COMPLETED BY ARCHITECT — list confirmed department names here]`

---

## 4. Execution Boundaries

| Agent | Reads From | Writes To | Cannot Touch |
|-------|-----------|-----------|--------------|
| Solution Architect | repo root | docs/, ARCHITECTURE.md | data/, src/ |
| DE Generic | data/raw/, configs/generic/ | data/cleaned/, reports/ | data/domain/, data/analytics/ |
| DE Domain | data/cleaned/, configs/domain/ | data/domain/ | data/raw/, data/cleaned/, data/analytics/ |
| Data Analyst | data/cleaned/, data/domain/ | data/analytics/, reports/ | data/raw/, data/cleaned/, data/domain/ |
| Business Consultant | reports/, docs/ | docs/workshops/, docs/decisions/ | data/ (any) |
| Migration Lead | reports/, docs/ | docs/migration/ | data/ (any) |

---

## 5. Multi-Sheet Workbook Strategy

### Scenario A: Same dataset split across sheets (>1M rows)
**Strategy**: Merge sheets before cleaning
```yaml
# In YAML config:
source:
  file: employees_2024.xlsx
  sheet_strategy: merge
  sheets: [Sheet1, Sheet2, Sheet3]
  merge_dedup_key: employee_id
```

### Scenario B: Different datasets in same workbook
**Strategy**: Process each sheet as an independent dataset
```yaml
# In YAML config:
source:
  file: hr_master_2024.xlsx
  sheet_strategy: split
  sheets:
    - name: Employees
      output_name: employees
    - name: Departments
      output_name: departments
    - name: Positions
      output_name: positions
```

### Scenario C: Double / multi-level column headers
**Strategy**: Declared in YAML, flattened by header_handler.py
```yaml
# In YAML config:
header:
  type: multi          # single | multi | auto
  header_rows: [0, 1]  # row indices of header rows
  separator: "_"       # used to join multi-level names
  remove_repeated: true
```

---

## 6. Data Quality Framework

### Risk Levels

| Level | Definition |
|-------|-----------|
| LOW | Minor formatting issues, no business impact |
| MEDIUM | Missing values in non-critical fields, cardinality anomalies |
| HIGH | Missing primary keys, broken referential integrity, critical nulls |

### Quality Checks (Mandatory per dataset)

- [ ] Row count logged before and after every operation
- [ ] Null % per column
- [ ] Cardinality per column
- [ ] Duplicate check (full row + key level)
- [ ] Required columns present
- [ ] Unique identifier validity
- [ ] Date range sanity (no future dates in historical fields)
- [ ] Referential integrity (declared in YAML)
- [ ] Parquet row count == source row count (post-write verification)

---

## 7. Canonical Model Roadmap

> **The canonical model is NOT finalized and must NOT block EDA.**

| Phase | Status | Description |
|-------|--------|-------------|
| EDA | 🟢 Active | Understand legacy data structure |
| Field Inventory | 🟡 In Progress | Document all fields across sources |
| Semantic Mapping | ⚪ Not Started | Map legacy fields to business meaning |
| Canonical Proposal | ⚪ Not Started | Draft proposed harmonized model |
| Conflict Resolution | ⚪ Not Started | Resolve cross-department harmonization conflicts |
| Canonical Freeze | ⚪ Not Started | Enforce constraints for transformation |

---

## 8. Migration Risk Categories

| Category | Examples |
|----------|---------|
| Master Data Quality | Missing IDs, duplicates, orphaned records |
| Referential Integrity | FK violations, missing parent records |
| Business Logic Encoding | Status codes, workflow states in data |
| Historical Consistency | Date gaps, retroactive edits, soft deletes |
| Volume & Performance | >1M row datasets, join complexity |
| Schema Incompatibility | Acumatica field constraints vs legacy structure |

---

## 9. Trade-offs & Decisions

`[TO BE COMPLETED BY ARCHITECT — document key architectural decisions and their trade-offs here]`

| Decision | Options Considered | Chosen Approach | Rationale |
|----------|-------------------|-----------------|-----------|
| ... | ... | ... | ... |

---

## 10. Open Questions

`[TO BE COMPLETED BY ARCHITECT — list unresolved architectural questions]`

1.
2.
3.

---

*Last updated by: Solution Architect Agent*
*Date: `[TO BE FILLED ON GENERATION]`*
