# Requirements

## 1. Requirement Status Labels

- **Implemented:** present in the code and verified by tests or artifacts.
- **Planned:** identified for a future version.
- **Deferred to V2:** not in the current implementation scope.
- **Not Applicable:** not supported by the current architecture.

## 2. Functional Requirements

| ID | Requirement | Status | Related Module / Function | Verification |
|---|---|---|---|---|
| FR-001 | Retrieve product JSON from the configured API | Implemented | `src/api_client.py:get_json()` | API client tests |
| FR-002 | Use a reusable requests session | Implemented | `src/main.py:fetch_products()` | Session is passed to `get_json()` |
| FR-003 | Collect all API pages | Implemented | `fetch_products()` | Pagination tests and run behavior |
| FR-004 | Retry transient failures | Implemented | `calculate_retry_delay()`, `get_retry_after_seconds()`, `get_json()` | API client retry tests |
| FR-005 | Save raw JSON snapshots | Implemented | `src/storage.py:save_raw_data()` | Storage tests |
| FR-006 | Load and inspect raw snapshots | Implemented | `src/data_loader.py` | Loader tests |
| FR-007 | Validate snapshot structure | Implemented | `validate_snapshot_structure()` | Validator tests |
| FR-008 | Reject invalid records while accepting valid records | Implemented | `validate_snapshot()` | Validator tests |
| FR-009 | Preserve original source record numbers | Implemented | `accepted_record_numbers` and checkpoint metadata | Validator and loader tests |
| FR-010 | Save accepted-record checkpoints | Implemented | `save_accepted_records()` | Storage tests |
| FR-011 | Load checkpoint structure safely | Implemented | `load_accepted_checkpoint()` | Loader tests |
| FR-012 | Clean accepted text and tag fields | Implemented | `src/data_cleaner.py` | Cleaner tests |
| FR-013 | Keep cleaning independent from raw data | Implemented | `deepcopy()` | Nested-copy tests |
| FR-014 | Record structured cleaning issues | Implemented | `_create_cleaning_issue()`, `clean_products()` | Cleaner tests |
| FR-015 | Save cleaned JSON datasets | Implemented | `save_cleaned_data()` | Storage tests |
| FR-016 | Reload cleaned datasets with structural validation | Implemented | `load_cleaned_dataset()` | Loader tests |
| FR-017 | Run seven post-cleaning quality checks | Implemented | `assess_data_quality()` | Quality tests |
| FR-018 | Save unified validation, cleaning, and quality reports | Implemented | `save_quality_report()` | Storage tests |
| FR-019 | Export Products CSV | Implemented | `_prepare_product_row()`, `export_analysis_data()` | Exporter tests |
| FR-020 | Export Reviews CSV | Implemented | `_prepare_review_rows()`, `export_analysis_data()` | Exporter tests |
| FR-021 | Write logs to console and file | Implemented | `setup_logger()` | Source and runtime behavior |
| FR-022 | Save rejected records to a dedicated artifact | Not Implemented | Not applicable | No storage function currently exists |
| FR-023 | Store data in SQLite | Deferred to V2 | No database module | README and source confirm no implementation |
| FR-024 | Perform EDA or visualization | Deferred to V2 | No EDA module | No implemented tests or outputs |

## 3. Non-Functional Requirements

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| NFR-001 | Preserve raw source snapshots | Implemented | Separate `data/raw/` storage |
| NFR-002 | Prevent cleaning mutations of raw/accepted structures | Implemented | Deep-copy cleaning tests |
| NFR-003 | Preserve source record lineage | Implemented | Source record number metadata |
| NFR-004 | Use UTC timestamps for artifact names and metadata | Implemented | Storage and export timestamp helpers |
| NFR-005 | Separate pipeline responsibilities | Implemented | Dedicated modules for collection, validation, cleaning, quality, and export |
| NFR-006 | Produce readable Unicode JSON and CSV | Implemented | `ensure_ascii=False`, UTF-8 and UTF-8-sig output |
| NFR-007 | Provide explicit error and edge-case tests | Implemented | Unit test suite |
| NFR-008 | Keep source limitations visible | Implemented | README and documentation |
| NFR-009 | Avoid unsupported performance guarantees | Implemented | No claims or SLAs in the repository |
| NFR-010 | Provide maintainable rule versions | Implemented | Validation and cleaning version fields |

## 4. Requirement Traceability

| Requirement | Implementation | Test | Evidence |
|---|---|---|---|
| FR-001 to FR-004 | `src/api_client.py` and `src/main.py` | `tests/test_api_client.py` | HTTP, retry, JSON, and pagination behavior |
| FR-005 | `save_raw_data()` | `test_storage.py` | Raw snapshot creation and preservation |
| FR-006 | `load_raw_snapshot()` | `test_data_loader.py` | JSON loading and Unicode preservation |
| FR-007 to FR-009 | `validate_snapshot()` | `test_data_validator.py` | Structure, ID, required fields, and lineage behavior |
| FR-010 to FR-011 | Accepted storage/loading functions | Storage and loader tests | Checkpoint metadata and record counts |
| FR-012 to FR-014 | Cleaner functions | `test_data_cleaner.py` | Text, brand, tag, idempotency, and deep-copy behavior |
| FR-015 to FR-016 | Cleaned storage/loading | Storage and loader tests | Metadata and structure validation |
| FR-017 | `assess_data_quality()` | `test_data_quality.py` | Seven quality-check tests |
| FR-018 | `save_quality_report()` | `test_storage.py` | Unified report saving |
| FR-019 to FR-020 | `export_analysis_data()` | `test_data_exporter.py` | CSV columns, rows, nesting, Unicode |
