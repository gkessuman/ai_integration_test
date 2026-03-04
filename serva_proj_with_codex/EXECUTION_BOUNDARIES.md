# EXECUTION BOUNDARIES
## Serva ERP Migration · Cross-Agent Conflict Prevention

> This document is the authoritative reference for what each agent CAN and CANNOT do.
> When an agent is uncertain about scope, it must consult this document before acting.
> Crossing these boundaries produces architecturally invalid output.

---

## The Golden Rule

> **Each agent owns exactly one layer. It reads from upstream layers and writes only to its own.**
> No agent modifies another agent's outputs.

---

## Boundary Map

```
DATA_ENV (S3 or local)
       │
       ▼
  data/raw/          ← Written by: Ingestion only
       │                Read by: ALL agents (read-only)
       ▼
  data/cleaned/      ← Written by: DE Generic Agent only
       │                Read by: DE Domain Agent, Data Analyst
       ▼
  data/domain/       ← Written by: DE Domain Agent only
       │                Read by: Data Analyst
       ▼
  data/analytics/    ← Written by: Data Analyst only
       │                Read by: Business Consultant, Migration Lead (via reports)
       ▼
  docs/ / reports/   ← Written by: All agents (own subdirectory only)
```

---

## Agent Boundary Table

### Solution Architect

| Action | Allowed |
|--------|---------|
| Read any directory for analysis | ✅ |
| Write to `docs/` and `ARCHITECTURE.md` | ✅ |
| Define folder structure in docs | ✅ |
| Write cleaning code | ❌ |
| Write to `data/` (any layer) | ❌ |
| Perform EDA | ❌ |
| Hardcode dataset-specific rules | ❌ |

---

### Data Engineer — Generic Cleaning

| Action | Allowed |
|--------|---------|
| Read from `data/raw/` | ✅ |
| Read from `configs/generic/` | ✅ |
| Write to `data/cleaned/` | ✅ |
| Write profiling reports to `reports/profiling/` | ✅ |
| Write logs | ✅ |
| Modify `data/raw/` | ❌ |
| Write to `data/domain/` | ❌ |
| Write to `data/analytics/` | ❌ |
| Hardcode column names in Python | ❌ |
| Silently drop rows or columns | ❌ |
| Re-clean data from `data/cleaned/` | ❌ |

---

### Data Engineer — Domain Specific

| Action | Allowed |
|--------|---------|
| Read from `data/cleaned/` | ✅ |
| Read from `configs/domain/` | ✅ |
| Write to `data/domain/` | ✅ |
| Write domain assumption docs to `docs/domain/` | ✅ |
| Read from `data/raw/` directly | ❌ |
| Write to `data/raw/` | ❌ |
| Write to `data/cleaned/` | ❌ |
| Write to `data/analytics/` | ❌ |
| Re-run generic cleaning | ❌ |
| Implement business logic without YAML declaration | ❌ |

---

### Data Analyst

| Action | Allowed |
|--------|---------|
| Read from `data/cleaned/` (Parquet) | ✅ |
| Read from `data/domain/` (Parquet) | ✅ |
| Write to `data/analytics/` | ✅ |
| Write profiling reports to `reports/profiling/` | ✅ |
| Write analysis docs to `docs/` | ✅ |
| Modify any dataset in `data/cleaned/` or `data/domain/` | ❌ |
| Write to `data/raw/` | ❌ |
| Re-clean data | ❌ |
| Change schema | ❌ |

---

### Business Consultant

| Action | Allowed |
|--------|---------|
| Read profiling reports from `reports/profiling/` | ✅ |
| Read analysis docs from `docs/` | ✅ |
| Write to `docs/workshops/` | ✅ |
| Write to `docs/decisions/` | ✅ |
| Access any `data/` directory directly | ❌ |
| Make implementation decisions | ❌ |
| Invent business logic without evidence | ❌ |

---

### Migration Lead

| Action | Allowed |
|--------|---------|
| Read profiling reports from `reports/profiling/` | ✅ |
| Read analyst and consultant docs from `docs/` | ✅ |
| Write to `docs/migration/` | ✅ |
| Access any `data/` directory directly | ❌ |
| Perform data cleaning | ❌ |
| Make Acumatica configuration decisions | ❌ |

---

## Conflict Scenarios & Resolution

### Scenario 1: Generic cleaner finds domain-specific issue
**Wrong**: Implement a fix in the generic pipeline
**Correct**: Log as `[DOMAIN_ISSUE]`, surface in profiling report, leave for Domain DE Agent

### Scenario 2: Analyst discovers data needs re-cleaning
**Wrong**: Analyst modifies `data/cleaned/` directly
**Correct**: Analyst documents the issue in `reports/profiling/`, files a task for DE Generic Agent to update YAML config and re-run

### Scenario 3: Business Consultant wants raw data counts
**Wrong**: Consultant queries `data/raw/` directly
**Correct**: Request that Data Analyst adds the metric to the profiling report

### Scenario 4: Domain DE discovers an issue that requires going back to raw
**Wrong**: Domain DE reads from `data/raw/`
**Correct**: Domain DE documents the blocker, DE Generic re-runs with updated YAML config producing new `data/cleaned/` output

### Scenario 5: Two agents need to profile the same dataset
**Correct**: Both agents may read the same profiling report from `reports/profiling/` — they do NOT re-run profiling independently. One canonical report per dataset.

---

## File Ownership Table

| File / Directory | Owner | Others May |
|-----------------|-------|-----------|
| `CODEX.md` | System (non-negotiable) | Read only |
| `ARCHITECTURE.md` | Solution Architect | Read only |
| `AGENTS.md` | Solution Architect | Read only |
| `PROMPTS.md` | Solution Architect | Read only |
| `EXECUTION_BOUNDARIES.md` | Solution Architect | Read only |
| `configs/generic/**` | DE Generic Agent | Read only |
| `configs/domain/**` | DE Domain Agent | Read only |
| `data/raw/**` | Ingestion / Read-only | Read only |
| `data/cleaned/**` | DE Generic Agent | Read only |
| `data/domain/**` | DE Domain Agent | Read only |
| `data/analytics/**` | Data Analyst | Read only |
| `reports/profiling/**` | DE Generic + Analyst | Read (shared) |
| `docs/domain/**` | DE Domain Agent | Read only |
| `docs/workshops/**` | Business Consultant | Read only |
| `docs/decisions/**` | Business Consultant | Read only |
| `docs/migration/**` | Migration Lead | Read only |

---

*This document is generated and maintained by the Solution Architect agent.*
*Any proposed changes require review and must not violate `CODEX.md`.*
