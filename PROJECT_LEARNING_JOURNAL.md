# Egyptian E-commerce Product Intelligence Collector
# Project Learning Journal

> **Purpose:** This document is the chronological learning and engineering record
> for the project. It explains the concepts learned, the implementation decisions,
> verified behavior, problems encountered, and remaining future work.

| Property | Current value |
|---|---|
| Project level | DA-01 — Data Collection and Acquisition |
| Difficulty | DA-01 / L1 — Beginner learning-roadmap classification |
| Primary language | Python |
| Current learning stage | Version 1 end-to-end data collection and preparation pipeline completed; documentation and portfolio finalization |
| Project scope | Version 1 implemented |
| EDA scope | Deferred to Version 2 |
| Last update | December 15, 2026 |
| Latest full test result | 227 tests ran; OK |

This journal combines historical learning with the current implementation. Earlier
project states are identified as historical when they no longer describe the
repository.

L1 describes the project's original learning-roadmap level. It does not imply that
the complete current implementation is technically simple: the project now includes
pagination, retries, structured validation, cleaning, lineage tracking, data-quality
assessment, unified reporting, and CSV export.

---

# 1. Project Overview

## 1.1 Business Scenario

The original scenario imagined an online retailer or analyst needing product
information for catalog, category, brand, price, and availability analysis.
The project was designed as a learning introduction to a maintainable data
acquisition and preparation pipeline.

The current source is DummyJSON. DummyJSON provides mock or simulated product
data. It must not be presented as verified Egyptian retailer data, real Egyptian
prices, actual sales, or real consumer behavior.

## 1.2 Problem Statement

A public API response is not automatically ready for downstream use. It can have:

- pagination,
- nested objects and arrays,
- missing optional values,
- duplicate identifiers,
- inconsistent types,
- invalid numeric values,
- cross-field inconsistencies,
- uncertain source units,
- and no persistent record of collection or transformation.

The project addresses these problems by separating collection, raw storage,
loading, validation, cleaning, lineage, quality assessment, reporting, and export.

## 1.3 Project Aim

Create a local, repeatable Python pipeline that collects mock product data,
preserves source evidence, accepts or rejects records according to explicit rules,
cleans a separate copy, reports quality, and creates reusable CSV exports.

## 1.4 Learning and Engineering Objectives

### Technical objectives

- Implement REST API collection and pagination.
- Implement centralized HTTP handling and retries.
- Preserve raw and processed artifacts.
- Validate snapshot and record structures.
- Maintain source record lineage.
- Clean selected fields without mutating source objects.
- Run post-cleaning quality checks.
- Export Products and Reviews datasets.

### Learning objectives

- Understand HTTP, JSON, Python dictionaries/lists, logging, exceptions,
  timestamps, pathlib, mocking, unit tests, and data-pipeline separation.

### Data-quality objectives

- Make completeness, data types, validity, uniqueness, consistency, nested
  integrity, and lineage explicit and measurable.

### Documentation objectives

- Maintain a data dictionary, architecture, requirements, testing, and learning
  documentation that matches the implementation.

## 1.5 Version 1 and Version 2

**Version 1 — implemented:** collection, validation, cleaning, accepted checkpoints,
cleaned persistence, data-quality assessment, unified reporting, and CSV export.

**Version 2 — deferred:** exploratory data analysis, statistical analysis,
univariate/multivariate analysis, visualization, analytical findings, and
dashboard/reporting. These activities are not implemented in Version 1.

## 1.6 Technology Stack

| Technology | Purpose | Current use |
|---|---|---|
| Python | Main implementation language | Active |
| `requests` | HTTP communication | Active |
| `logging` | Console and file logs | Active |
| `json` | Raw, checkpoint, cleaned, and report JSON | Active |
| `csv` | Products and Reviews exports | Active |
| `pathlib` | Filesystem paths | Active |
| `unittest` / `unittest.mock` | Automated testing | Active |
| VS Code | Editing and launch configuration | Active |
| Pandas | Historical/future data-processing technology | Not used by the current cleaner/export modules |
| NumPy | Present in the environment | Not used as a pipeline dependency |
| SQLite | Future optional storage | Not implemented |

---

# 2. Data Source Selection and Limitations

The project uses:

```text
https://dummyjson.com/products
```

DummyJSON was selected because it is publicly accessible, returns structured JSON,
supports `limit` and `skip`, has no API key requirement for this use case, and
provides realistic-looking fields useful for learning. It is not a real Egyptian
market source.

Source fitness is a separate concern from technical validity. A dataset can be
valid JSON and internally consistent while still being unsuitable for a real
business conclusion.

The project therefore does not assume:

- a price currency,
- weight units,
- dimension units,
- real Egyptian retailer prices,
- real stock availability,
- or real review identities.

Alternative sources such as Open Food Facts were discussed historically, but no
other source is currently integrated.

---

# 3. Project Environment and Initialization

## 3.1 Virtual Environment

The project uses a local Python virtual environment. A standard Windows setup is:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.main
```

The virtual environment isolates project dependencies from other Python
installations. `.venv/` and `__pycache__/` are generated local directories and
are excluded from the main documentation tree.

## 3.2 Packages and `__init__.py`

The `src/` directory is a Python package because it contains `__init__.py`.
Module-based execution is used:

```powershell
python -m src.main
```

This is preferable for package/import behavior over assumptions based on running
`python src/main.py` from a different working directory.

## 3.3 Requirements

`requirements.txt` is used for dependency installation. `pip freeze > requirements.txt`
is a capture of installed packages, while a curated requirements file is a
maintainable declaration of the project's intended dependencies.

## 3.4 VS Code Launch Configuration

`.vscode/launch.json` contains a launch configuration named `Run Collector` that
uses the `debugpy` type, the `launch` request, the `src.main` module, and
`${workspaceFolder}` as `cwd`. Its console is the integrated terminal.

## 3.5 `.gitignore`

The repository ignores Python caches, virtual environments, environment files,
logs, and IDE folders. Log and generated artifact directories may still exist
locally.

## 3.6 Current Project Structure

```text
Egyptian E-commerce Product Intelligence Collector/
├── data/
│   ├── raw/
│   ├── validated/
│   ├── processed/
│   ├── reports/
│   └── exports/
├── docs/
│   ├── data_dictionary.md
│   ├── project_overview.md
│   ├── requirements.md
│   ├── system_analysis_and_design.md
│   ├── architecture.md
│   ├── pipeline_reference.md
│   ├── testing_strategy.md
│   ├── business_metrics_and_impact.md
│   ├── decisions_and_tradeoffs.md
│   ├── plan.md
│   └── backlog.md
├── logs/
│   └── collector.log
├── src/
│   ├── api_client.py
│   ├── data_cleaner.py
│   ├── data_exporter.py
│   ├── data_loader.py
│   ├── data_quality.py
│   ├── data_validator.py
│   ├── logger_config.py
│   ├── main.py
│   └── storage.py
├── tests/
├── .vscode/
│   └── launch.json
├── .gitignore
├── PROJECT_LEARNING_JOURNAL.md
├── README.md
└── requirements.txt
```

---

# 4. API and Data Format Foundations

## 4.1 REST and HTTP

A REST API exposes resources through URLs and HTTP methods. This project uses a
GET request to retrieve product resources. It sends no authentication request
and requires no API key.

`requests.get()` is not called directly throughout `main.py`; the centralized
`src/api_client.py:get_json()` function creates and sends the requests through a
reusable `requests.Session`.

## 4.2 HTTP Status Codes

The response status indicates the request result:

- 2xx: success.
- 4xx: usually client/request semantics.
- 5xx: server-side failure.

`response.raise_for_status()` converts an unsuccessful HTTP status into a
`requests.exceptions.HTTPError`.

## 4.3 JSON and Python Values

JSON objects become Python dictionaries, arrays become lists, strings become
`str`, numbers become `int` or `float`, booleans become `bool`, and JSON `null`
becomes `None`.

The API response is first expected to be a dictionary. `get_json()` raises
`ValueError` if `response.json()` returns another JSON root type.

## 4.4 Timeouts and Exceptions

The current request timeout is 20 seconds for each call. A timeout does not limit
the whole pipeline; it limits waiting for an individual HTTP call.

The API client distinguishes timeout/connection exceptions and selected HTTP status
codes from permanent or unclassified request failures.

---

# 5. API Collection and Pagination

## 5.1 Why Pagination Matters

`limit` controls the requested page size, and `skip` controls the offset. The
project requests 50 records at a time.

## 5.2 Pagination Loop

`fetch_products()` in `src/main.py` initializes `skip = 0` and `total = None`, then:

1. sends `{"limit": 50, "skip": skip}`;
2. reads `data["products"]`;
3. initializes `total` from `data["total"]`;
4. rejects an unexpected empty page;
5. extends the complete product list;
6. advances `skip` by the number of returned products;
7. repeats while `skip < total`.

The loop uses `list.extend()` because the page's products should be appended as
individual list elements. `append()` would add the entire page list as one nested
element.

The final count is compared with the declared `total`. A mismatch raises
`ValueError`.

## 5.3 Duplicate ID Detection

Collection-level logging separately identifies duplicate IDs with:

```python
len(all_products) - len(set(product_ids))
```

This is an inspection after collection. The more complete duplicate-ID policy is
the validation stage, which rejects duplicate records after the first valid ID.

---

# 6. Logging and the Centralized API Client

## 6.1 Logging Objectives

Structured logging records request attempts, status codes, retry decisions,
validation summaries, cleaning counts, quality checks, exported file paths, and
handled failures.

## 6.2 Logger Configuration

`setup_logger()` in `src/logger_config.py`:

- creates a project-level `logs/` directory;
- creates `logs/collector.log`;
- uses a console handler and a file handler;
- sets both handlers to INFO;
- disables logger propagation;
- avoids duplicate handlers when the same named logger already exists.

The formatter includes timestamp, level, logger name, and message.

## 6.3 Requests Session

`requests.Session()` is created once in `main()`. It is reused for all paginated
requests. Session reuse centralizes shared HTTP configuration and connection
behavior.

## 6.4 Centralized API Responsibilities

`get_json()` owns:

- request attempts;
- response status handling;
- JSON parsing;
- retryable exception classification;
- Retry-After handling;
- fallback backoff;
- waiting between attempts.

The caller receives either a parsed dictionary or an exception. It does not receive
a silent partially parsed value.

---

# 7. Retry Strategy and API Reliability

## 7.1 Permanent versus Transient Failures

Timeouts and connection errors are treated as retryable. HTTP statuses 408, 429,
500, 502, 503, and 504 are retryable. Other HTTP status codes are not retried.

Unclassified request exceptions are not retried.

## 7.2 Attempts

The configuration is:

- `MAX_RETRIES = 3`;
- `total_attempts = MAX_RETRIES + 1`, or four total attempts.

## 7.3 Backoff Formula

The current local backoff is:

```text
wait = min(8, 1 * 2 ** (retry_number - 1))
wait = random.uniform(max(0.1, wait - 1), wait + 1)
```

This is additive/symmetric jitter around exponential backoff, not Full Jitter.
The older journal may have discussed Full Jitter, but the current source generates
a random delay inside bounds around the exponential value.

## 7.4 Retry-After

For a retryable HTTP error:

1. the `Retry-After` header is checked;
2. a missing header returns `None`;
3. a non-negative integer string is converted to a float number of seconds;
4. a negative integer string is invalid and returns `None`;
5. a valid non-integer `Retry-After` value is parsed as an HTTP-date string;
6. a future HTTP date is converted to remaining seconds;
7. a valid HTTP date in the past is clamped to `0.0`, not converted to `None`;
8. an invalid HTTP-date value or a parsing error returns `None`.

In `get_json()`, a returned `0.0` is a server-provided delay and is used directly;
it does not trigger fallback to exponential backoff. Only `None` triggers the
local-backoff fallback.

## 7.5 GET Idempotency

Retries are appropriate for the current GET collection because the request is
read-only. For writes, the API contract would need stronger idempotency and replay
controls.

## 7.6 Mocked Retry Tests

Retry tests use `unittest.mock` to simulate sessions, responses, exceptions, and
sleep calls. This makes the tests deterministic and avoids depending on real API
failures.

---

# 8. Automated Testing Foundations

Unit tests verify individual behavior rather than starting the live pipeline.
`unittest` provides test discovery, fixtures, assertions, and test classes.
`Mock` and `patch` isolate HTTP sessions and waiting behavior.

The suite progressed through:

- API retry tests;
- raw loading/storage tests;
- snapshot validation tests;
- cleaner tests;
- accepted/cleaned/quality-report storage tests;
- loader tests;
- data-quality tests;
- CSV exporter tests.

A passing unit suite does not prove an actual live collection completed. It only
proves the tested functions under the represented fixtures.

---

# 9. Raw Data Persistence and Loading

## 9.1 Raw Data

Raw data is the original API representation preserved before cleaning or
transformation. It is useful for reprocessing, auditing, and investigating source
behavior.

## 9.2 Raw Snapshot

`save_raw_data()` writes:

```text
data/raw/products_YYYYMMDDTHHMMSS_ffffffZ.json
```

The UTC collection timestamp and filename use microseconds.

The snapshot structure is:

```json
{
  "metadata": {
    "source_url": "https://dummyjson.com/products",
    "collected_at_utc": "ISO-8601 UTC timestamp",
    "record_count": 194
  },
  "products": []
}
```

## 9.3 Loading

`load_raw_snapshot()` uses `_load_json_file()` to read UTF-8 JSON.
`inspect_raw_snapshot()` reports root type, keys, metadata fields, product count,
and first-product fields without modifying the snapshot.

It raises or propagates file, decoding, and JSON decode errors.

---

# 10. Data Validation

## 10.1 Validation versus Cleaning

Validation asks whether values and structures satisfy rules. Cleaning changes
accepted copies into a more consistent representation. The pipeline validates
before cleaning.

## 10.2 Snapshot Validation

`validate_snapshot_structure()` requires:

- dictionary root;
- dictionary metadata;
- list products;
- valid HTTPS source URL;
- valid timezone-aware UTC collection timestamp;
- non-negative integer record count;
- record count equal to products length.

A fatal snapshot mismatch stops processing.

## 10.3 Record Validation

`validate_product()` requires:

- dictionary record;
- positive integer unique ID;
- nonblank title;
- nonblank category;
- finite, non-negative price.

Optional fields receive warnings for unexpected types or invalid ranges.

Validation also checks:

- discount percentage;
- rating;
- stock;
- minimum order quantity;
- weight;
- brand;
- SKU;
- text fields;
- availability status;
- stock/status consistency;
- tags;
- dimensions;
- metadata timestamps and URLs;
- reviews;
- images;
- thumbnail.

## 10.4 Errors and Warnings

An `ERROR` rejects a record. A `WARNING` does not reject a record. The first
duplicate ID is accepted and later duplicate records are rejected.

The validation report contains:

- `metadata`
- `accepted_records`
- `accepted_record_numbers`
- `rejected_records`
- `issues`
- `summary`

## 10.5 Why Validation Is First

Cleaning should not invent repairs for records whose identity or required fields
are invalid. Validation provides an explicit boundary and retains rejected records
for diagnosis.

---

# 11. Data Cleaning and Standardization

## 11.1 Conservative Cleaning

The cleaner changes formatting or representation only when the rule is explicit.
It does not lowercase text, rewrite categories, translate descriptions, convert
numeric units, or infer missing business facts.

## 11.2 Deep Copy

`clean_product_text_fields()` uses `deepcopy()` so nested `meta`, `dimensions`,
and `reviews` structures remain independent from the input object.

## 11.3 Text Cleaning

`clean_text()` strips only leading and trailing whitespace. Internal whitespace,
capitalization, and punctuation are preserved.

`clean_optional_text()` performs the same operation and converts whitespace-only
optional text to `None`.

The standard text fields are `title`, `description`, `category`, and `sku`.
Unexpected non-string values are preserved and reported.

## 11.4 Brand Handling

If `brand` is missing, the cleaner adds `brand: None` and records a cleaning issue.
Whitespace-only strings become `None`. Existing `None` values are preserved.
Unexpected non-string brands are preserved and reported.

## 11.5 Tag Cleaning

`clean_tags()`:

- normalizes scalar strings and numbers to lists;
- normalizes `None` or unsupported scalar values to an empty list;
- trims string tags;
- removes empty strings;
- converts numeric items to strings;
- removes unsupported items;
- retains duplicate cleaned tags;
- records duplicate/tag-normalization issues.

Duplicate tags are retained because silent removal would change cardinality.

## 11.6 Cleaning Issues

Every issue contains severity, field, action, message, original value, and cleaned
value. It can contain item indexes and duplicate indexes. Collection-level cleaning
adds `record_number` and `product_id`.

## 11.7 Idempotency

Cleaning is idempotent for implemented text and tag transformations: cleaning a
cleaned value does not change it again.

## 11.8 Current Cleaning Scope

The cleaner does not modify numeric values, dimensions, stock/status, timestamps,
URLs, barcodes, nested reviews, category mappings, or missing fields other than
`brand`.

---

# 12. Data Lineage and Accepted Checkpoints

## 12.1 Data Lineage

Data lineage identifies how a processed value relates to its source. It is more
than a product ID because a product ID can be duplicated or come from a source
that has different identifiers.

## 12.2 Source Record Numbers

`source_record_numbers` preserves the original one-based positions of accepted
products in the raw snapshot. This remains correct when rejected records exist
between accepted records.

This concept was a later improvement to a previously simpler record-number
approach, which would have used accepted-list positions and could lose original
lineage after filtering.

## 12.3 Accepted Checkpoint

`save_accepted_records()` writes:

```text
data/validated/accepted_products_YYYYMMDDTHHMMSS_ffffffZ.json
```

Its metadata includes:

- `source_url`
- `raw_snapshot_file`
- `raw_collected_at_utc`
- `checkpoint_created_at_utc`
- `raw_record_count`
- `accepted_record_count`
- `source_record_numbers`
- `validation_rules_version`

It contains accepted product objects in its `products` array.

`load_accepted_checkpoint()` validates this structure and the lineage metadata.
It does not repeat product-level validation.

---

# 13. Cleaned Dataset Persistence and Loading

## 13.1 Separate Storage

Cleaned data is stored separately from raw and accepted data so source evidence
is preserved and downstream stages can be rerun.

`save_cleaned_data()` writes:

```text
data/processed/cleaned_products_YYYYMMDDTHHMMSS_ffffffZ.json
```

## 13.2 Cleaned Metadata

The cleaned dataset metadata includes source and checkpoint provenance, collection
and processing timestamps, counts, source record numbers, validation rules
version, and cleaning rules version.

Cleaning issue details are not stored as a separate array in the cleaned dataset;
they are recorded in the unified quality report.

## 13.3 Reload and Structural Verification

`load_cleaned_dataset()` verifies:

- JSON root and metadata dictionaries;
- product list;
- required metadata strings;
- count fields;
- accepted/cleaned count consistency;
- accepted count not exceeding raw count;
- source record number structure;
- product dictionaries.

`main.py` reloads the cleaned dataset before quality assessment and export.

---

# 14. Data Quality Assessment

## 14.1 Validation versus Data Quality

Snapshot and record validation are pre-cleaning gates. Post-cleaning assessment
examines a cleaned dataset and can report field values, types, nesting, uniqueness,
consistency, and lineage failures.

## 14.2 The Seven Implemented Checks

| Check | Purpose | Failure condition |
|---|---|---|
| `required_fields_completeness` | Required top-level completeness | Missing or blank `id`, `title`, `category`, or `price` |
| `expected_data_types` | Top-level/nested type correctness | Unexpected field or nested type |
| `value_validity` | Numeric/range validity | Invalid or non-finite values, ranges, or tags |
| `unique_product_ids` | Product ID uniqueness | Positive integer ID appears in more than one record |
| `stock_availability_consistency` | Stock/status agreement | Missing values or invalid status/stock combinations |
| `nested_integrity` | Required nested structures and fields | Missing/invalid dimensions, reviews, or meta |
| `lineage_integrity` | Dataset count and source-position integrity | Invalid counts or source record numbers |

The implementation helper functions include `_is_missing()`,
`_has_expected_type()`, `_get_nested_type_issues()`,
`_get_value_validity_issues()`, `_get_duplicate_product_id_groups()`,
`_get_consistency_issues()`, `_get_nested_integrity_issues()`, and
`_get_lineage_integrity_issues()`.

### Required fields

The required fields are exactly `id`, `title`, `category`, and `price`.
Brand is optional.

### Validity

The checks include price >= 0, discount 0–100, rating 0–5, stock >= 0,
weight >= 0, minimum quantity >= 1, positive finite dimensions, review ratings
1–5, and nonblank tags.

### Stock consistency

`Out of Stock` requires stock 0. `In Stock` or `Low Stock` requires stock greater
than zero. Missing values and unknown statuses fail.

### Nested integrity

Dimensions require width, height, and depth. Reviews require rating, comment,
date, reviewerName, and reviewerEmail. Meta requires createdAt, updatedAt,
barcode, and qrCode. Timestamp fields must be timezone-aware ISO 8601 strings.

## 14.3 Quality Dimensions

The actual dimensions are completeness, data types, validity, uniqueness,
consistency, nested integrity, and lineage integrity.

## 14.4 Quality Report Metrics

The report summary includes:

- `total_products`
- `total_checks`
- `passed_checks`
- `failed_checks`
- `total_issues`
- `issues_by_severity`

Metrics include:

- `missing_values`
- `duplicate_product_ids`
- `products_with_duplicate_ids`
- `invalid_values`
- `products_with_quality_issues`

Every data-quality issue has severity `error`.

## 14.5 Cleaning Issues versus Quality Issues

- Validation issue: raised before cleaning.
- Cleaning issue: documents a transformation or cleaning condition.
- Data-quality issue: raised after cleaning by a post-cleaning rule.

Cleaning issues do not automatically create failed quality checks.

## 14.6 Latest Current Evidence

In the December 14, 2026 report:

- 194 products;
- 7 checks;
- 7 passed;
- 0 failed;
- 0 data-quality issues;
- 92 cleaning issues for missing brands.

The 92 cleaning issues are normalized missing-brand actions, not quality failures.

## 14.7 No Composite Quality Score

The project does not assign a weighted quality score. A score would require an
agreed weighting model and could hide whether completeness, validity, or lineage
was responsible. Check-level results are more transparent.

---

# 15. Unified Data Quality Reporting

`main.py` combines the validation report, cleaning summary/issues, and quality
assessment into a unified report.

`save_quality_report()` writes:

```text
data/reports/data_quality_report_YYYYMMDDTHHMMSS_ffffffZ.json
```

The top-level structure is:

```json
{
  "report_metadata": {},
  "pipeline_metadata": {},
  "validation": {},
  "cleaning": {},
  "data_quality": {}
}
```

The report links raw, accepted, and cleaned filenames and records rule versions.
Its purpose is diagnosis and provenance, not duplication of full product datasets.

---

# 16. Analysis-Ready CSV Export

## 16.1 Why Export Separately

CSV export is deliberately separate from cleaning and quality assessment. The
cleaned JSON preserves nested structures, while CSV exposes tabular datasets.

## 16.2 Products CSV

`export_analysis_data()` writes:

```text
data/exports/products_YYYYMMDDTHHMMSS_ffffffZ.csv
```

It has one row per product. Dimensions and metadata are flattened. `tags` and
`images` are JSON-serialized strings. The exact columns are documented in the
[Data Dictionary](docs/data_dictionary.md).

## 16.3 Reviews CSV

It writes:

```text
data/exports/reviews_YYYYMMDDTHHMMSS_ffffffZ.csv
```

It has one row per review and is linked to the product through `product_id`.
`review_index` is one-based and represents the review's position in the source
product list.

The reviewer export includes `reviewerEmail`; these are mock-source values but
should be reviewed before public publication.

## 16.4 Encoding

Both CSV files use UTF-8 BOM encoding (`utf-8-sig`) and newline handling for
spreadsheet compatibility. Unicode text is preserved.

## 16.5 Analysis-Ready is not EDA

Analysis-ready means the data is in reusable tabular form. It does not mean
exploratory analysis, statistics, dashboards, or business conclusions were
performed.

---

# 17. Complete End-to-End Pipeline

The actual order in `src/main.py` is:

1. initialize logging;
2. create a requests session;
3. collect paginated products;
4. save a raw snapshot;
5. load the snapshot;
6. inspect the snapshot;
7. validate snapshot and products;
8. save accepted checkpoint;
9. load accepted checkpoint;
10. clean accepted products;
11. save cleaned dataset;
12. load cleaned dataset;
13. assess post-cleaning quality;
14. build unified quality report;
15. save quality report;
16. export Products and Reviews CSV;
17. log final collection and completion inspection.

```mermaid
flowchart TD
    A[Initialize logger] --> B[Create requests.Session]
    B --> C[Collect paginated pages]
    C --> D[Save raw snapshot]
    D --> E[Load and inspect snapshot]
    E --> F[Validate records]
    F --> G[Save accepted checkpoint]
    G --> H[Load and clean accepted records]
    H --> I[Save cleaned dataset]
    I --> J[Reload cleaned dataset]
    J --> K[Assess seven quality checks]
    K --> L[Save unified report]
    L --> M[Export Products and Reviews CSV]
```

Fatal snapshot or structural errors stop processing. Rejected records remain in
the validation report and do not enter the accepted checkpoint. Quality failures
are reported but do not currently stop CSV export.

---

# 18. Current Project Structure and File Responsibilities

| File | Responsibility |
|---|---|
| `src/main.py` | Pipeline orchestration and completion logging |
| `src/api_client.py` | HTTP sessions are not created here, but request/retry/JSON behavior is centralized |
| `src/logger_config.py` | Named logger, console handler, file handler |
| `src/storage.py` | Raw, accepted, cleaned, and report persistence |
| `src/data_loader.py` | JSON loading and structural integrity checks |
| `src/data_validator.py` | Snapshot and record validation |
| `src/data_cleaner.py` | Conservative text/tag cleaning and issue creation |
| `src/data_quality.py` | Seven post-cleaning quality checks |
| `src/data_exporter.py` | Products and Reviews CSV export |

Test modules correspond to these responsibilities:

- `tests/test_api_client.py`
- `tests/test_data_loader.py`
- `tests/test_storage.py`
- `tests/test_data_validator.py`
- `tests/test_data_cleaner.py`
- `tests/test_data_quality.py`
- `tests/test_data_exporter.py`

---

# 19. Timeline and Learning Progression

| Order | Date | Stage | Learning and implementation | Status |
|---|---|---|---|---|
| 1 | Nov. 26, 2026 | Project initialization | Environment, folders, package structure | Implemented |
| 2 | Nov. 26, 2026 | API exploration | HTTP, JSON, product fields | Implemented |
| 3 | Nov. 26 onward | Pagination | `limit`, `skip`, aggregation, completeness | Verified |
| 4 | Nov. 29, 2026 | Logging/API client | Logger, Session, centralized GET | Verified |
| 5 | Nov. 30 onward | Retry reliability | Backoff, jitter, Retry-After | Verified |
| 6 | Dec. 1–2, 2026 | Raw persistence/loading | Snapshots, metadata, UTF-8 JSON | Verified |
| 7 | Dec. 1–2, 2026 | Validation | Snapshot, record, nested, error/warning rules | Verified |
| 8 | Dec. 3–4, 2026 | Cleaning | Text/tags, deep copy, issue tracking | Verified |
| 9 | Dec. 2026 | Accepted/cleaned persistence | Checkpoints, lineage, cleaned reload | Implemented and tested |
| 10 | Dec. 2026 | Quality/report/export | Seven checks, unified report, CSV datasets | Implemented and tested |
| 11 | Dec. 14, 2026 | Latest artifact evidence | 194 products, 582 reviews, 227-test suite context | Verified by artifacts and tests |
| 12 | Dec. 15, 2026 | Documentation finalization | README and technical documentation updated | Implemented |

The precise first implementation date of every later module was not independently
verified at line level. The table uses verified or clearly qualified evidence.

---

# 20. Problems Encountered, Solutions, and Engineering Lessons

| Problem | Diagnosis | Solution | Lesson |
|---|---|---|---|
| Module import/context errors | Running modules without the project package context | Use `python -m src.main` from project root | Execution context matters |
| Page count mismatch | API may return fewer or more records than expected | Aggregate and compare final count with `total` | Collection completeness is a real validation step |
| Duplicate product IDs | Set-based detection only showed count | Separate record validation and keep first duplicate policy | Duplicate detection needs a record policy |
| Duplicate logger handlers | A named logger could gain handlers repeatedly | Return existing configured logger when handlers exist | Logger setup must be idempotent |
| Retry error response can be `None` | `HTTPError.response` is optional | Check for `None` before reading status/header | Defensive exception handling |
| Retry tests depend on network | Real failures are unreliable | Mock sessions, responses, and sleep | Unit tests should isolate external dependencies |
| Raw data could be mutated | Cleaning directly may alter nested shared objects | Use deep copy | Raw preservation requires input independence |
| Accepted-list positions lost source lineage | Filtering shifts indices | Add source record numbers to accepted checkpoint | Data lineage must cross filtering boundaries |
| Cleaning and quality were confused | Both can identify problems but operate at different stages | Separate issue types and report sections | Cleaning action is not necessarily a quality failure |
| Duplicate tags | A list can contain repeated values after trimming | Retain duplicates and report them | Do not silently change cardinality |
| Missing brand | Source omits brand and cleaner needs consistency | Normalize to `None` | Missing optional values need a documented policy |
| Nested CSV export | JSON nested objects do not map naturally to one flat row | Flatten dimensions/meta and JSON-serialize lists | Export design should be explicit |
| Documentation drift | Implementation can outgrow old plans | Update docs from source and tests | Documentation is a maintained engineering artifact |

---

# 21. Design Decisions and Trade-offs

- **Mock source:** suitable for development but unsuitable for real market claims.
- **Limit/skip pagination:** simple and compatible with the current API.
- **Session reuse:** efficient and centralized.
- **Retry policy:** resilience with bounded attempts and server delay support.
- **Raw snapshot preservation:** stronger auditability at the cost of more files.
- **Validation before cleaning:** prevents guessing repairs for invalid records.
- **First duplicate ID accepted:** simple deterministic duplicate policy.
- **Accepted checkpoint:** creates a reproducible pre-cleaning boundary.
- **Source record lineage:** preserves origin through filtering.
- **Deep-copy cleaning:** protects raw/nested objects.
- **Missing brand as `None`:** consistent optional representation.
- **Duplicate tags retained:** avoids silent cardinality changes.
- **Seven quality checks:** explicit and explainable rather than a single opaque score.
- **Unified report:** connects stage evidence but duplicates some issue details.
- **Standard-library CSV:** minimal dependencies and predictable schemas.
- **Separate Products/Reviews files:** reflects different row cardinalities.
- **UTF-8-sig:** improves spreadsheet compatibility but adds a BOM.
- **EDA deferred:** Version 1 remains a data collection/preparation pipeline.

Related decisions are documented in
[decisions_and_tradeoffs.md](docs/decisions_and_tradeoffs.md).

---

# 22. Latest Verification Evidence

## 22.1 Automated tests

The latest full unit-test verification used:

```powershell
python -m unittest discover -s tests -v
```

Result:

```text
Ran 227 tests
OK
```

The latest run was on December 15, 2026.

## 22.2 Latest observed pipeline artifacts

The latest verified report and exports correspond to:

```text
Raw snapshot:
data/raw/products_20261214T222637_111474Z.json

Accepted checkpoint:
data/validated/accepted_products_20261214T222637_324688Z.json

Cleaned dataset:
data/processed/cleaned_products_20261214T222637_525143Z.json

Quality report:
data/reports/data_quality_report_20261214T222637_723846Z.json

CSV export:
data/exports/products_20261214T222637_749837Z.csv
data/exports/reviews_20261214T222637_749837Z.csv
```

Observed results:

| Area | Evidence |
|---|---|
| Collection | 194 products; 50, 50, 50, 44 |
| Validation | 194 accepted; 0 rejected; 0 warnings; 0 errors |
| Cleaning | 194 input; 194 cleaned; 92 issues |
| Quality | 7 checks; 7 passed; 0 failed; 0 data-quality issues |
| Export | 194 product rows; 582 review rows |

The unit suite and the successful pipeline artifacts are separate evidence.

---

# 23. Current Implementation Status

## Implemented and verified

- API collection and pagination.
- Session reuse and centralized HTTP handling.
- Retry and Retry-After behavior.
- Logging.
- Raw snapshot persistence/loading.
- Snapshot and product validation.
- Accepted/rejected record separation.
- Accepted checkpoint storage/loading.
- Cleaning and cleaning issue reporting.
- Source record lineage.
- Cleaned dataset storage/loading.
- Seven quality checks.
- Unified quality report.
- Products and Reviews CSV export.
- Automated unit tests.

## Implemented but with limited coverage

- The live `main()` orchestration is evidenced by generated artifacts, but no full
  `main()` integration test is explicitly implemented.
- Rejected records exist in validation reports but have no dedicated persistent
  rejected-record JSON artifact.
- Quality failures are reported but do not currently stop export.

## Deferred to Version 2

- Exploratory data analysis.
- Descriptive statistical analysis.
- Product/review visualizations.
- Analytical findings and business insights.
- Dashboard or BI reporting.

## Longer-term proposals

- Genuine permitted Egyptian data source.
- Database persistence.
- Scheduling and automation.
- Monitoring.
- Additional integrations.

---

# 24. Current Learning Stage and Next Milestone

**Current learning stage:** Version 1 end-to-end data collection and preparation
pipeline completed — documentation and portfolio finalization.

The next Version 1 activities are repository and portfolio readiness:

- final journal and README review;
- documentation consistency;
- reproducibility checks;
- test and artifact verification;
- repository audit.

EDA should not begin until the project explicitly moves to Version 2.

---

# 25. Concepts Glossary

| Concept | Meaning in this project |
|---|---|
| API | HTTP interface used to retrieve product JSON |
| REST | Resource-oriented HTTP API style |
| GET | Read-only HTTP request used for collection |
| Status code | HTTP result classification |
| Query parameter | `limit` and `skip` values sent with requests |
| JSON | Source, checkpoint, processed, and report format |
| Serialization | Converting Python values to JSON/CSV text |
| Pagination | Splitting a collection across pages |
| Retry | Repeating an eligible failed request |
| Backoff | Increasing delay between retries |
| Jitter | Randomized delay around an expected backoff bound |
| Retry-After | Server-provided retry delay or HTTP date |
| Idempotency | A repeated read has no write side effect |
| Session | Reusable HTTP connection/client configuration |
| Logging | Recording pipeline events and failures |
| Handler | Destination for log output |
| Formatter | Log line structure |
| Unit test | Isolated test of a function or module behavior |
| Mock | Simulated dependency or response |
| Snapshot | Timestamped raw collection artifact |
| Checkpoint | Accepted-record state saved before cleaning |
| Validation | Rule-based pre-cleaning rejection/warning |
| Data cleaning | Deterministic transformation of accepted records |
| Deep copy | Independent copy of nested Python objects |
| Data provenance | Record of source and collection context |
| Data lineage | Relationship between processed and source record positions |
| Completeness | Required fields not missing or blank |
| Validity | Values meet types and ranges |
| Consistency | Fields agree logically |
| Uniqueness | Valid IDs occur only once |
| Nested integrity | Nested objects and required fields are present |
| CSV | One-table-per-file analysis export |
| UTF-8 BOM | BOM-prefixed UTF-8 text for spreadsheet compatibility |
| Analysis-ready data | Structured tabular export, not completed analysis |
| Pipeline orchestration | Coordination of stages in `main()` |
| Separation of concerns | Each stage has a distinct responsibility |

---

# 26. Learning Resources

Official references useful to this project:

- Python: https://docs.python.org/3/
- Python unittest: https://docs.python.org/3/library/unittest.html
- Python unittest.mock: https://docs.python.org/3/library/unittest.mock.html
- Requests: https://requests.readthedocs.io/
- JSON: https://docs.python.org/3/library/json.html
- CSV: https://docs.python.org/3/library/csv.html
- Logging: https://docs.python.org/3/library/logging.html
- Pathlib: https://docs.python.org/3/library/pathlib.html
- DummyJSON: https://dummyjson.com/docs/products
- SQLite: https://www.sqlite.org/docs.html
- Pandas: https://pandas.pydata.org/docs/
- Git: https://git-scm.com/doc

Pandas and SQLite are future or learning resources unless future implementation
is added; they are not evidence of a current V1 implementation.

---

# 27. Change Log and Journal Maintenance

| Date | Milestone | Status |
|---|---|---|
| Nov. 26, 2026 | Project initialization/API exploration | Implemented |
| Nov. 29, 2026 | Logging and centralized API client | Verified |
| Nov. 30 onward | Retry strategy and API reliability | Verified |
| Dec. 1–4, 2026 | Raw persistence, validation, and cleaning | Verified |
| Dec. 2026 | Checkpoints, lineage, quality, report, and CSV export | Implemented |
| Dec. 14, 2026 | Latest pipeline artifact evidence | Verified |
| Dec. 15, 2026 | Full suite and documentation finalization | Verified |

For future updates, add the stage name, objective, concepts, implementation,
failure modes, verification, status, and next milestone.

Labels:

- `Implemented`: code exists.
- `Verified`: tests or reliable artifacts confirm behavior.
- `Discussed`: a concept was explained but not implemented.
- `Proposed`: a future option was suggested.
- `Planned`: selected for future work.
- `Deferred to V2`: intentionally outside the current scope.
- `Blocked`: blocked by a dependency or unresolved decision.

Code written is not automatically verified. Verification requires tests or
reliable execution evidence.

## Documentation Links

- [README](README.md)
- [Project Overview](docs/project_overview.md)
- [Requirements](docs/requirements.md)
- [System Analysis and Design](docs/system_analysis_and_design.md)
- [Architecture](docs/architecture.md)
- [Pipeline Reference](docs/pipeline_reference.md)
- [Data Dictionary](docs/data_dictionary.md)
- [Testing Strategy](docs/testing_strategy.md)
- [Business Metrics and Impact](docs/business_metrics_and_impact.md)
- [Design Decisions and Trade-offs](docs/decisions_and_tradeoffs.md)
- [Project Plan](docs/plan.md)
- [Project Backlog](docs/backlog.md)
