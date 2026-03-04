# CLEANING CONFIG SCHEMA
## Serva ERP Migration · Generic Cleaning Framework

> This document defines the YAML configuration schema used by the Generic Data Cleaning Agent.
> All cleaning behavior must be declared here — Python code is domain-agnostic.
> If YAML is incomplete or invalid → the pipeline raises a validation error and halts.

---

## 0. Key Principles

- **One YAML file per dataset** (or per sheet if using `split` strategy)
- **No defaults that silently change behavior** — be explicit
- **Output must declare  CSV or Parquet** —should be indicated in the yaml file
- **All column names, types, and rules come from YAML** — never hardcoded in Python

---

## 1. Full Schema Reference

```yaml
# ============================================================
# SERVA ERP — GENERIC CLEANING CONFIG
# Agent: Data Engineer — Generic
# ============================================================

metadata:
  dataset_name: string              # Required. Logical name (used in output filenames and reports)
  department: string                # Required. e.g. hr | sales | procurement | finance
  description: string               # Optional. Human-readable description for documentation
  source_system: string             # Optional. Legacy system name (e.g. "Sage 300", "Custom ERP")
  version: string                   # Optional. Config version for audit trail (e.g. "1.0.0")

source:
  type: local | s3                  # Required. Overrides DATA_ENV if specified
  path: string                      # Required. File path or S3 key (env vars supported: ${VAR})

  # --- Sheet Strategy ---
  sheet_strategy: single | merge | split
  # single: one sheet, one output
  # merge: multiple sheets → merged into one output (same schema, e.g. large dataset split across sheets)
  # split: multiple sheets → separate output per sheet (different schemas in same workbook)

  # If sheet_strategy = single:
  sheet_name: string                # Sheet name or index (0-based integer)

  # If sheet_strategy = merge:
  sheets: [string | int, ...]       # List of sheet names or indices to merge
  merge_dedup_key: string           # Column to use for deduplication after merge (optional)

  # If sheet_strategy = split:
  sheets:
    - name: string                  # Sheet name in workbook
      output_name: string           # Used as dataset_name for this sheet's output

header:
  type: single | multi | auto
  # single: one header row (standard)
  # multi: multiple header rows (e.g. merged/grouped Excel headers) → flattened to one
  # auto: pipeline attempts to detect

  header_row: int                   # 0-based row index of header (used when type=single)
  header_rows: [int, ...]           # 0-based row indices (used when type=multi)
  separator: string                 # Separator for joining multi-level header names (default: "_")
  remove_repeated: true | false     # Remove rows where values match header names (default: false)
  skip_rows: int                    # Number of rows to skip before header (default: 0)

column_renames:                     # Optional. Map legacy column names → canonical names
  "Legacy Column Name": new_column_name
  "Another Old Name": better_name

required_columns:                   # List of columns that must exist after renaming
  - column_name_1
  - column_name_2

data_types:                         # Explicit type casting (no implicit casting allowed)
  column_name: str | int | float | bool | date | datetime
  # date/datetime: triggers date standardization pipeline (→ MM/DD/YYYY)

date_columns:                       # Columns to standardize to MM/DD/YYYY
  - column_name_1
  - column_name_2

unique_identifier:
  columns: [string, ...]            # One or more columns that form the unique key
  allow_nulls: true | false         # Whether nulls are allowed in the key (default: false)
  action: flag | error              # flag: log duplicates, continue | error: halt pipeline

cleaning_rules:
  strip_whitespace:
    enabled: true | false
    columns: all | [column_name, ...]
  
  remove_empty_rows:
    enabled: true | false
  
  standardize_nulls:                # Values to treat as null
    enabled: true | false
    null_values: ["N/A", "NULL", "none", "-", ""]
    columns: all | [column_name, ...]
  
  flag_negative_values:             # Flag (do NOT remove) unexpected negatives
    enabled: true | false
    columns: [column_name, ...]
  
  custom_rules:                     # Future extension point — not active yet
    []

output:
  base_path: string                 # Base output directory or S3 prefix (env vars supported)
  
  csv:
    enabled: true | false           # Must be true (both formats required)
    encoding: utf-8-sig             # Default: utf-8-sig (preserves BOM for Excel compatibility)
    overwrite: true | false
  
  parquet:
    enabled: true | false           # Must be true (both formats required)
    engine: pyarrow                 # Always pyarrow
    compression: snappy | gzip | none
    overwrite: true | false
  
  verify_row_count: true | false    # Re-read Parquet and verify row count == source (default: true)

profiling:
  enabled: true | false
  output_path: reports/profiling/${DEPARTMENT}/${DATASET_NAME}.md
  non_blocking: true                # Profiling failure must not halt the pipeline
```

---

## 2. Example Configs

### Example A: Standard Single-Sheet Dataset

```yaml
metadata:
  dataset_name: employees
  department: hr
  description: Employee master data extract from Sage 300
  source_system: Sage 300
  version: "1.0.0"

source:
  type: s3
  path: s3://${S3_BUCKET_NAME}/raw/hr/employees_20240101.xlsx
  sheet_strategy: single
  sheet_name: Employees

header:
  type: single
  header_row: 0
  remove_repeated: true

column_renames:
  "Emp ID": employee_id
  "Emp Name": employee_name
  "Dept Code": department_code
  "Hire Date": hire_date
  "Term Date": termination_date
  "Salary Amt": salary_amount

required_columns:
  - employee_id
  - employee_name
  - hire_date

data_types:
  employee_id: str
  salary_amount: float
  hire_date: date
  termination_date: date

date_columns:
  - hire_date
  - termination_date

unique_identifier:
  columns: [employee_id]
  allow_nulls: false
  action: flag

cleaning_rules:
  strip_whitespace:
    enabled: true
    columns: all
  remove_empty_rows:
    enabled: true
  standardize_nulls:
    enabled: true
    null_values: ["N/A", "NULL", "none", "-", "", " "]
    columns: all
  flag_negative_values:
    enabled: true
    columns: [salary_amount]

output:
  base_path: ${OUTPUT_BASE_PATH}/hr/
  csv:
    enabled: true
    encoding: utf-8-sig
    overwrite: true
  parquet:
    enabled: true
    engine: pyarrow
    compression: snappy
    overwrite: true
  verify_row_count: true

profiling:
  enabled: true
  output_path: reports/profiling/hr/employees.md
  non_blocking: true
```

---

### Example B: Large Dataset Split Across Multiple Sheets (Same Schema)

```yaml
metadata:
  dataset_name: sales_orders
  department: sales
  description: Sales order lines — data volume exceeds 1M rows, split across 3 sheets
  version: "1.0.0"

source:
  type: s3
  path: s3://${S3_BUCKET_NAME}/raw/sales/orders_2024.xlsx
  sheet_strategy: merge
  sheets: [Jan-Jun, Jul-Dec_Pt1, Jul-Dec_Pt2]
  merge_dedup_key: order_line_id

header:
  type: single
  header_row: 0
  remove_repeated: true

column_renames:
  "Order #": order_number
  "Line #": order_line_id
  "Cust ID": customer_id
  "Ord Date": order_date
  "Ship Date": ship_date
  "Unit Price": unit_price
  "Qty": quantity
  "Ext Price": extended_price

required_columns:
  - order_number
  - order_line_id
  - customer_id
  - order_date

data_types:
  order_number: str
  order_line_id: str
  customer_id: str
  unit_price: float
  quantity: int
  extended_price: float
  order_date: date
  ship_date: date

date_columns:
  - order_date
  - ship_date

unique_identifier:
  columns: [order_number, order_line_id]
  allow_nulls: false
  action: flag

cleaning_rules:
  strip_whitespace:
    enabled: true
    columns: all
  remove_empty_rows:
    enabled: true
  standardize_nulls:
    enabled: true
    null_values: ["N/A", "NULL", "none", "-", ""]
    columns: all
  flag_negative_values:
    enabled: true
    columns: [unit_price, extended_price]

output:
  base_path: ${OUTPUT_BASE_PATH}/sales/
  csv:
    enabled: true
    encoding: utf-8-sig
    overwrite: true
  parquet:
    enabled: true
    engine: pyarrow
    compression: snappy
    overwrite: true
  verify_row_count: true

profiling:
  enabled: true
  output_path: reports/profiling/sales/sales_orders.md
  non_blocking: true
```

---

### Example C: Different Datasets in the Same Workbook

```yaml
metadata:
  dataset_name: hr_master_workbook
  department: hr
  description: HR master workbook containing employees, departments, and positions
  version: "1.0.0"

source:
  type: s3
  path: s3://${S3_BUCKET_NAME}/raw/hr/hr_master_2024.xlsx
  sheet_strategy: split
  sheets:
    - name: Employees
      output_name: employees
    - name: Departments
      output_name: departments
    - name: Positions
      output_name: positions

# Note: When sheet_strategy = split, each sheet uses its own column_renames,
# required_columns, and data_types declared below as a list parallel to sheets.
# Each sheet's output follows: {base_path}/{output_name}.csv / .parquet
```

---

### Example D: Double/Multi-Level Column Headers

```yaml
metadata:
  dataset_name: budget_actuals
  department: finance
  description: Budget vs actuals with two-row merged Excel headers
  version: "1.0.0"

source:
  type: local
  path: ${DATA_RAW_PATH}/finance/budget_actuals_2024.xlsx
  sheet_strategy: single
  sheet_name: 0

header:
  type: multi
  header_rows: [0, 1]
  separator: "_"
  remove_repeated: true
  skip_rows: 0
  # Result: "Budget_Q1", "Budget_Q2", "Actual_Q1", "Actual_Q2" etc.
```

---

## 3. Environment Variables Reference

```bash
# Required
DATA_ENV=local | s3
S3_BUCKET_NAME=your-bucket-name
AWS_DEFAULT_REGION=us-east-1

# For local mode
DATA_RAW_PATH=./data/raw
OUTPUT_BASE_PATH=./data/cleaned

# For S3 mode (use IAM roles preferred — avoid static keys)
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...

# Template: .env.example (never commit .env)
```

---

## 4. Validation Rules

The pipeline will **halt with a descriptive error** (not silently continue) if:

| Condition | Error Type |
|-----------|-----------|
| YAML is missing required fields | `ConfigValidationError` |
| Required columns not found after renaming | `RequiredColumnsMissingError` |
| Unique identifier contains nulls (when `allow_nulls: false`) | `UniqueIdentifierNullError` |
| Parquet row count ≠ source row count | `OutputVerificationError` |
| Sheet not found in workbook | `SheetNotFoundError` |
| Unknown data type in `data_types` | `InvalidDataTypeError` |

---

*This schema is maintained by the Solution Architect and Data Engineer agents.*
*Version changes require a PR with rationale documented.*
