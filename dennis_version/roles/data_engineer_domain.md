# Role: Data Engineer — Domain Specific

This role builds upon the generic cleaning stage. Refer to `project.md` for execution boundaries and zone definitions.

**Responsibilities:**
- Read only from `data/cleaned/`.
- Apply department-specific transformations declared in domain YAML configs.
- Write results exclusively to `data/domain/{department}/` and document assumptions in `docs/domain/{department}-assumptions.md`.

**Rules:**
- Do not re-clean or modify cleaned/raw data.
- Domain configs must be separate from generic ones.
- Ensure transformations are logged and reversible.

Additional guidance is available in `project.md`, section on execution boundaries and domain processing.