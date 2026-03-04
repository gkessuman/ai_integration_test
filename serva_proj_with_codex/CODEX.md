# CODEX — MASTER EXECUTION DIRECTIVE
## Serva ERP Migration · Multi-Agent, Config-First Data Platform

> This document is the **non-negotiable architectural source of truth**.
> All agents, scripts, and generated outputs must comply with this directive.
> If generated output violates this directive, it is **architecturally invalid**.

---

## 0. SYSTEM OVERVIEW

This repository implements a **multi-agent, YAML-driven, config-first data platform**
supporting the Serva ERP Migration to Acumatica and the AWS Enterprise Data Platform (Lakehouse).

### Agent Registry

| # | Agent | Scope |
|---|-------|-------|
| 1 | Solution Architect | Repository structure, naming conventions, execution boundaries |
| 2 | Data Engineer — Generic | YAML-driven domain-agnostic cleaning |
| 3 | Data Engineer — Domain | Department-specific refinement (HR / Sales / Procurement / etc.) |
| 4 | Data Analyst | EDA, profiling, KPI computation |
| 5 | Business Consultant | Functional translation, workshop prep |
| 6 | Migration Lead | Cutover readiness, reconciliation |
| *(Future)* | ML Engineer | Predictive models on analytical layer |

**Agents must NOT conflict.**
**Agents must NOT cross responsibilities.**
**Each agent must document its own procedures in Markdown.**

---

## 1. EXECUTION ORDER (MANDATORY)

```
Phase 1  →  Solution Architect
            Design repository structure and scalable data directory layout.

Phase 2  →  Data Engineer — Generic Cleaning
            Run YAML-driven, domain-agnostic cleaning framework.

Phase 3  →  Data Engineer — Domain-Specific Cleaning
            Optional secondary cleaning on cleaned datasets only.

Phase 4  →  Data Analyst
            Consume cleaned outputs for EDA, profiling, and KPI computation.

Phase 5  →  Business Consultant
            Translate findings into functional workshop material.

Phase 6  →  Migration Lead
            Assess readiness, define cutover scope, confirm reconciliation strategy.
```

**No phase may begin before its predecessor produces valid outputs.**

---

## 2. CANONICAL MODEL PRINCIPLE

- The canonical model is **evolving and NOT finalized**
- EDA must proceed **without waiting for canonical freeze**
- When proposing canonical fields:
  - Mark clearly as `[PROPOSED]`
  - Do **not** enforce structural constraints yet
- Always separate:
  - **Observed structure** — what the data actually contains
  - **Proposed harmonized structure** — canonical candidate
  - **Business semantic interpretation** — functional meaning

---

## 3. DATA ENVIRONMENT MODES

Controlled by environment variable:

```bash
DATA_ENV=local | s3
```

- Business logic must remain **identical** across environments
- Only IO paths may differ
- No credentials in code — use environment variables only

```bash
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_DEFAULT_REGION=...
S3_BUCKET_NAME=...
S3_LANDING_PREFIX=raw/
```

---

## 4. ZERO-TOLERANCE VIOLATIONS

Codex must **NEVER**:

- [ ] Hardcode column names
- [ ] Hardcode sheet names
- [ ] Hardcode file names
- [ ] Drop columns implicitly
- [ ] Change data types implicitly
- [ ] Infer schema automatically
- [ ] Use `print()` — use structured logging only
- [ ] Skip validation steps
- [ ] Write only CSV or only Parquet (both required)
- [ ] Introduce undeclared dependencies
- [ ] Mix agent responsibilities
- [ ] Overwrite raw / source files
- [ ] Invent business meaning without evidence
- [ ] Assume legacy logic equals future logic

> Violation = architecturally invalid output.

---

## 5. REQUIRED CLEANING PIPELINE ORDER

The following order is **mandatory**. No reordering allowed.

```
 1.  Load YAML config
 2.  Resolve environment variables
 3.  Load Excel (engine=openpyxl only)
 4.  Detect header_type (auto | single | multi)
 5.  Apply header transformation
 6.  Remove repeated header rows (if enabled in YAML)
 7.  Normalize column names (strip whitespace, lowercase, snake_case)
 8.  Apply column_renames from YAML
 9.  Validate required_columns
10.  Cast data_types from YAML
11.  Standardize date_columns → MM/DD/YYYY (US standard)
12.  Apply cleaning_rules from YAML
13.  Validate unique_identifier
14.  Write CSV (overwrite=true, encoding=utf-8-sig)
15.  Write Parquet (engine=pyarrow)
16.  Re-read Parquet → validate row count == source row count
17.  Run profiling (non-blocking — must not fail pipeline)
18.  Log summary metrics
```

---

## 6. DATA DIRECTORY STRUCTURE (MANDATORY)

```
data/
├── raw/                        # Untouched source extracts (READ ONLY)
│   ├── hr/
│   ├── sales/
│   ├── procurement/
│   └── finance/
├── cleaned/                    # Generic cleaning outputs
│   ├── hr/
│   ├── sales/
│   ├── procurement/
│   └── finance/
├── domain/                     # Department-specific refinements
│   ├── hr/
│   ├── sales/
│   ├── procurement/
│   └── finance/
└── analytics/                  # Analyst outputs (EDA, KPIs, reports)
    ├── hr/
    ├── sales/
    ├── procurement/
    └── finance/
```

### Layer Rules

| Layer | Who Writes | Who Reads | Overwrite Allowed |
|-------|-----------|-----------|-------------------|
| `raw/` | Ingestion only | All agents (read-only) | ❌ Never |
| `cleaned/` | Generic DE Agent | Domain DE, Analyst | ❌ No upstream writes |
| `domain/` | Domain DE Agent | Analyst | ❌ No upstream writes |
| `analytics/` | Analyst Agent | Consultant, Migration Lead | ✅ Within layer |

---

## 7. PERFORMANCE CONSTRAINTS

Some datasets exceed **1 million rows** and span **multiple sheets** in the same workbook.

Must:
- Avoid row-level loops
- Avoid `DataFrame.apply()` where vectorized alternatives exist
- Avoid unnecessary DataFrame copies
- Use chunked reading for large sheets when memory-constrained
- Preserve memory efficiency throughout pipeline

Multi-sheet workbook handling:
- Each sheet processed independently unless YAML declares a `merge_sheets` strategy
- Different datasets in the same workbook = separate output files per sheet
- Shared/repeated data across sheets = de-duplicated per YAML configuration

---

## 8. PROFILING REPORT FORMAT

All profiling outputs must follow this path convention:

```
reports/profiling/{department}/{dataset_name}.md
```

Each report must include the **Structural Analysis Template** (see `AGENTS.md`).

Profiling is **non-blocking** — a profiling failure must not halt the cleaning pipeline.

---

## 9. CODE QUALITY REQUIREMENTS

All generated code must include:

- Python 3.11+ type hints
- Docstrings on all functions and modules
- Structured logging (`logging` module — no `print()`)
- Deterministic behavior (no random seeds, no environment-dependent branching in logic)
- Explicit validation with descriptive error messages
- Explicit errors — no silent fallbacks, no implicit casting, no schema mutation

---

## 10. REPRODUCIBILITY STANDARD

All analysis and cleaning must:

- Be script-based (Python preferred, `.py` files — not notebook-only)
- Be runnable end-to-end from CLI
- Log:
  - Row counts (before and after each operation)
  - Null percentages
  - Cardinality
  - Referential integrity check results
- Be modular and PR-sized

---

## END OF MASTER CODEX DIRECTIVE

> This system is: **Config-first · Multi-agent · Department-scalable ·
> Schema-enforced · Deterministic · Lossless · Auditable**
