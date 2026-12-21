# Pipeline Reference

## A. Repository Structure

```text
src/
tests/
data/raw/
data/validated/
data/processed/
data/reports/
data/exports/
docs/
logs/
.vscode/
README.md
PROJECT_LEARNING_JOURNAL.md
requirements.txt
.gitignore
```

Virtual environments and Python cache directories are intentionally omitted.

## B. Module Reference

### `src/main.py`

- Coordinates the complete pipeline.
- Public functions: `fetch_products()` and `main()`.
- Creates the session and invokes collection, storage, loading, validation,
  cleaning, quality, reporting, and export stages.
- Handled exceptions include request, value, key, OSError, and type errors.

### `src/api_client.py`

- Centralizes HTTP requests and retry behavior.
- Functions: `calculate_retry_delay()`, `get_retry_after_seconds()`, `get_json()`.
- Retryable statuses: 408, 429, 500, 502, 503, and 504.
- Maximum retries: 3; total attempts: 4.
- Supports integer and HTTP-date `Retry-After` values.

### `src/logger_config.py`

- Creates a named logger with console and `logs/collector.log` handlers.
- Prevents duplicate handlers for an existing logger.

### `src/storage.py`

- Saves raw, accepted, cleaned, and unified report JSON artifacts.
- Functions:
  - `save_raw_data()`
  - `save_accepted_records()`
  - `save_cleaned_data()`
  - `save_quality_report()`

### `src/data_loader.py`

- Loads and structurally validates JSON files.
- Functions:
  - `_load_json_file()` helper
  - `load_raw_snapshot()`
  - `load_accepted_checkpoint()`
  - `load_cleaned_dataset()`
  - `inspect_raw_snapshot()`

### `src/data_validator.py`

- Validates snapshot structure and individual products.
- Produces accepted, rejected, issue, and summary structures.
- Public functions: `is_valid_number()`, `parse_utc_timestamp()`,
  `is_valid_https_url()`, `create_issue()`, `validate_snapshot_structure()`,
  `validate_product()`, and `validate_snapshot()`.

### `src/data_cleaner.py`

- Cleans text and tags and preserves source lineage.
- Functions:
  - `clean_text()`
  - `clean_optional_text()`
  - `_create_cleaning_issue()`
  - `clean_tags()`
  - `clean_product_text_fields()`
  - `clean_products()`

### `src/data_quality.py`

- Performs seven post-cleaning quality checks.
- Public function: `assess_data_quality()`.
- Helper functions calculate completeness, types, validity, uniqueness,
  consistency, nested integrity, and lineage integrity.

### `src/data_exporter.py`

- Exposes `PRODUCT_COLUMNS` and `REVIEW_COLUMNS`.
- Writes UTF-8 BOM CSV files.
- Public function: `export_analysis_data()`.

## C. Function Reference

| Module | Function | Purpose | Input | Output |
|---|---|---|---|---|
| `main` | `fetch_products` | Collect and complete pagination | Session, logger | Product list |
| `api_client` | `get_json` | GET, retry, and parse JSON | Session, URL, params, logger, timeout | Dict |
| `api_client` | `get_retry_after_seconds` | Parse Retry-After | Response | Seconds or `None` |
| `api_client` | `calculate_retry_delay` | Calculate jittered backoff | Retry number | Float delay |
| `storage` | `save_raw_data` | Preserve source snapshot | Products, URL, logger | Raw file path |
| `data_loader` | `load_raw_snapshot` | Parse raw JSON | File path, logger | Python object |
| `data_validator` | `validate_snapshot` | Validate and split records | Snapshot, logger | Validation report |
| `storage` | `save_accepted_records` | Save accepted checkpoint | Accepted records, lineage, metadata | Checkpoint path |
| `data_loader` | `load_accepted_checkpoint` | Load and validate checkpoint | File path, logger | Dict |
| `data_cleaner` | `clean_products` | Clean collection | Products, source record numbers | Cleaned products and issues |
| `storage` | `save_cleaned_data` | Save cleaned dataset | Cleaned records, issues, metadata | Processed file path |
| `data_loader` | `load_cleaned_dataset` | Load and validate cleaned JSON | File path, logger | Dict |
| `data_quality` | `assess_data_quality` | Assess cleaned quality | Dataset, logger | Report dict |
| `storage` | `save_quality_report` | Save unified report | Report, logger | Report path |
| `data_exporter` | `export_analysis_data` | Write both CSV datasets | Cleaned dataset, logger | Dict of paths |

## D. Pipeline Stage Reference

| Stage | Input | Processing | Output | Failure |
|---|---|---|---|---|
| Logger setup | Optional logger name | Create console/file handlers | Logger | File/logging exception |
| API collection | URL and limit/skip | GET, retry, parse, paginate | Complete product list | Request or collection error |
| Raw storage | Product list and source URL | Create metadata and JSON | Raw snapshot | OSError or JSON failure |
| Loading | Raw path | Parse JSON | Python dict | JSON, Unicode, or file error |
| Validation | Raw snapshot | Snapshot and record checks | Accepted/rejected/issue report | Fatal snapshot `ValueError` |
| Accepted storage | Accepted records and lineage | Validate counts and save JSON | Accepted checkpoint | Input or file error |
| Cleaning | Accepted checkpoint | Deep-copy and clean text/tags | Cleaned products/issues | Type or count error |
| Cleaned storage | Cleaned products and metadata | Save JSON | Processed dataset | Input or file error |
| Cleaned loading | Processed path | Structural and lineage validation | Cleaned dataset | Structural mismatch |
| Quality | Cleaned dataset | Run seven checks | Quality report | Unexpected input structure |
| Unified reporting | Stage outputs | Merge and timestamp report | Report JSON | Input/file error |
| Export | Cleaned dataset | Flatten products/reviews and write CSV | Two CSV files | Structure or file error |

## E. Timeline Summary

| Order | Stage | Implementation | Module | Functions | Output |
|---|---:|---|---|---|---|
| 1 | Logger setup | Implemented | `logger_config.py` | `setup_logger()` | Logger |
| 2 | API request/session | Implemented | `api_client.py`, `main.py` | `get_json()`, `fetch_products()` | JSON responses/product list |
| 3 | Raw snapshot | Implemented | `storage.py` | `save_raw_data()` | `data/raw/*.json` |
| 4 | Snapshot inspection | Implemented | `data_loader.py` | `load_raw_snapshot()`, `inspect_raw_snapshot()` | Logs |
| 5 | Validation | Implemented | `data_validator.py` | `validate_snapshot()` | Validation report |
| 6 | Accepted checkpoint | Implemented | `storage.py` | `save_accepted_records()` | `data/validated/*.json` |
| 7 | Checkpoint reload | Implemented | `data_loader.py` | `load_accepted_checkpoint()` | Python dict |
| 8 | Cleaning | Implemented | `data_cleaner.py` | `clean_products()` | Cleaned products/issues |
| 9 | Cleaned storage/reload | Implemented | `storage.py`, `data_loader.py` | `save_cleaned_data()`, `load_cleaned_dataset()` | `data/processed/*.json` |
| 10 | Quality assessment | Implemented | `data_quality.py` | `assess_data_quality()` | Quality report dict |
| 11 | Unified report | Implemented | `storage.py` | `save_quality_report()` | `data/reports/*.json` |
| 12 | CSV export | Implemented | `data_exporter.py` | `export_analysis_data()` | Two CSV files |

## F. Pipeline Paths and Branches

- Successful collection stops when `skip >= total`.
- Retry-After headers take precedence over local backoff.
- Validation warnings do not reject records.
- Validation errors reject individual records.
- Fatal snapshot errors stop processing.
- Cleaning retains every accepted input record and returns issues.
- Quality failures are reported but do not currently stop CSV export.
- The top-level `main()` catch logs request, value, key, OS, and type failures.

## G. Glossary

| Term | Project meaning |
|---|---|
| Raw snapshot | Original API records and collection metadata preserved to JSON |
| Accepted checkpoint | Validated records and source positions before cleaning |
| Cleaning | Rule-based text/tag transformation of accepted copies |
| Lineage | Relationship from a processed row back to its raw record position |
| Validation issue | Pre-cleaning error or warning |
| Cleaning issue | Auditable normalization or detected cleaning condition |
| Data-quality issue | Post-cleaning quality failure |
| Completeness | Required fields not missing or blank |
| Validity | Value ranges and finite numeric rules |
| Consistency | Logical relationship between fields |
| Nested integrity | Required nested structures and fields |
| Analysis-ready data | Current CSV representation for external analysis tools |
