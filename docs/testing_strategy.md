# Testing Strategy

## 1. Testing Objectives

The tests verify unit behavior and file structures without starting the live
collection pipeline.

Primary goals are:

- correct API request and retry behavior;
- JSON loading and structural validation;
- snapshot and record validation;
- accepted/rejected record handling;
- cleaning determinism and idempotency;
- deep-copy behavior;
- checkpoint and cleaned-dataset storage;
- seven post-cleaning quality checks;
- Products and Reviews CSV schemas and content.

## 2. Test Environment

- Framework: Python `unittest`.
- Mocking: `unittest.mock`.
- Discovery command:

```powershell
python -m unittest discover -s tests -v
```

The suite should be run from the project root.

## 3. Verified Test Result

The repository suite was executed with discovery enabled. The verified result is:

- **227 tests run**
- **227 tests passed**
- **0 failures**

This result is a unit-suite result and not a live API or production deployment test.

## 4. Test Directory Structure

| File | Responsibility |
|---|---|
| `tests/test_api_client.py` | HTTP requests, statuses, retries, Retry-After, and backoff |
| `tests/test_data_loader.py` | Raw, accepted, cleaned JSON loading and structural checks |
| `tests/test_data_validator.py` | Snapshot and record validation |
| `tests/test_data_cleaner.py` | Text, optional text, tags, deep copy, and collection cleaning |
| `tests/test_data_quality.py` | Seven post-cleaning quality checks |
| `tests/test_storage.py` | Raw, accepted, cleaned, and quality-report storage |
| `tests/test_data_exporter.py` | Product/review CSV schemas and flattened exports |
| `tests/__init__.py` | Test package marker |

## 5. Unit Test Coverage

### API client

Tests cover success, timeout, connection error, retryable statuses, non-retryable
statuses, exhausted retries, invalid JSON, unexpected JSON root, Retry-After
seconds/dates, missing headers, and jitter/backoff calculation.

### Loader

Tests cover valid files, missing files, invalid JSON, unexpected root types,
nested Unicode data, and accepted/cleaned metadata and record counts.

### Validator

Tests cover snapshot structure, source URL, UTC timestamps, record counts,
invalid records, duplicate IDs, required fields, warnings, stock/status
consistency, dimensions, and review ratings.

### Cleaner

Tests cover text trimming, internal whitespace, capitalization, tabs/newlines,
optional text, tags, scalar conversion, unsupported values, duplicate tags,
missing brands, nested deep copies, idempotency, and source record context.

### Data quality

Tests cover the seven quality check areas:

- required-field completeness;
- expected types;
- value validity;
- duplicate IDs;
- stock/availability consistency;
- nested integrity;
- lineage integrity.

### Storage

Tests cover raw snapshot preservation, accepted checkpoints, cleaned datasets,
quality report structure, count validation, lineage validation, and missing files.

### Exporter

Tests cover both CSV files, exact columns, timestamp matching, one-row-per-product,
one-row-per-review, nested dimensions/meta flattening, JSON-list serialization,
Unicode, and review linkage.

## 6. Data Quality Distinction

| Area | Verification |
|---|---|
| Snapshot validation | Unit tests under `test_data_validator.py` |
| Record validation | Unit tests under `test_data_validator.py` |
| Cleaning behavior | Unit tests under `test_data_cleaner.py` |
| Post-cleaning quality | Unit tests under `test_data_quality.py` |
| Pipeline execution | Not covered by unit tests as a full live run |

## 7. Test Commands

Run all tests:

```powershell
python -m unittest discover -s tests -v
```

Run one test module:

```powershell
python -m unittest tests.test_data_quality -v
```

Other modules follow the same pattern.

## 8. Known Testing Gaps

The current suite does not establish:

- real DummyJSON availability;
- complete end-to-end execution through `main()`;
- a live pagination collection run;
- scheduling or repeated collection;
- database behavior, because no database exists;
- a quality score, because no score is implemented;
- real Egyptian market validity, because the source is mock data.

Tests also do not currently prove all theoretical malformed API structures or
network conditions, only the behaviors represented by mocks and fixtures.

## 9. Recommended Future Tests

These are proposals, not implemented coverage:

- an integration test for `main()` using mocked storage/API boundaries;
- exact quality-report schema tests;
- export-to-cleaned-dataset relationship tests;
- source snapshot checksum or provenance tests;
- storage rollback or partial-write tests;
- real permitted source contract tests.
