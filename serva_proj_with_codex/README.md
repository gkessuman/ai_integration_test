# Serva ERP Migration Data Platform

## Generic Cleaning Pipeline (Phase 2 Start)

Run the generic YAML-driven cleaning pipeline:

```bash
python -m src.cleaning.cli --config configs/generic/hr/employees_example.yaml
```

Notes:
- The sample config expects `data/raw/hr/employees_example.xlsx`.
- The pipeline currently supports local workbook input and writes CSV + Parquet.
- Profiling reports are generated as markdown and are non-blocking by configuration.
