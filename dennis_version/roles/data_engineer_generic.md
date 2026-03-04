# Role: Data Engineer — Generic Cleaning

Guidelines are provided by `project.md` (see sections on repository structure and cleaning operations).

**Responsibilities:**
- Implement a generic, YAML-driven cleaning pipeline that handles all workbook scenarios.
- Produce cleaned CSV/Parquet in `data/cleaned/` and profiling reports under `reports/profiling/`.
- Follow the eight cleaning operations defined in the project documentation (normalize, cast, validate, etc.).

**Rules:**
- Do not touch `data/raw/` or `data/domain/`.
- Log every transformation; do not drop data silently.
- Behavior must be domain-agnostic and driven by YAML.

See `project.md` for further details on profiling artifacts and execution boundaries.