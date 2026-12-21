# Project Plan

## 1. Project Vision

Create a documented, locally runnable data pipeline that preserves source
provenance and demonstrates responsible product-data preparation.

## 2. Project Goals

- Learn API collection and retry patterns.
- Preserve immutable raw API snapshots.
- Separate validation, cleaning, quality, reporting, and export stages.
- Provide unit-tested and maintainable Python modules.
- Document the mock-source limitation and future analytical scope.

## 3. Version 1 Objectives

1. Collect all paginated API products.
2. Save raw JSON snapshots.
3. Validate and split accepted/rejected records.
4. Save accepted checkpoints and cleaned datasets.
5. Assess post-cleaning quality.
6. Generate a unified quality report.
7. Export Products and Reviews CSV.
8. Provide complete implementation documentation.

## 4. Version 1 Scope

Implemented pipeline scope includes collection, validation, cleaning, quality,
reporting, and CSV export. It excludes database, dashboard, EDA, ML, scheduling,
and real Egyptian market integration.

## 5. Completed Milestones

| Milestone | Evidence | Status |
|---|---|---|
| API client and retry support | `src/api_client.py` and API tests | Completed |
| Pagination and collection orchestration | `src/main.py` | Completed |
| Logging | `src/logger_config.py` | Completed |
| Raw snapshots | `src/storage.py` | Completed |
| Snapshot and record validation | `src/data_validator.py` | Completed |
| Accepted checkpoint and lineage | Storage and loader modules | Completed |
| Text/tag cleaning | `src/data_cleaner.py` | Completed |
| Cleaned dataset storage and reload | Storage and loader modules | Completed |
| Seven quality checks | `src/data_quality.py` | Completed |
| Unified report | Storage and `main.py` | Completed |
| CSV exports | `src/data_exporter.py` | Completed |
| Unit test suite | 227 tests in `tests/` | Completed |
| Implementation documentation | `README.md` and `docs/` | Completed in this package |

## 6. Remaining V1 Finalization Tasks

The repository is substantively implemented. Remaining work is operational
rather than a substitute for this documentation package:

- run the suite after future code changes;
- verify a live collection in a permitted environment;
- add an integration-style `main()` test if desired;
- consider persisting rejected records as a separate artifact;
- keep documentation synchronized with future source changes.

## 7. Version 2 Scope

- Exploratory data analysis.
- Statistical exploration.
- Product/category/brand visualizations.
- Review analysis and analytical findings.
- Dashboard or reporting layer.
- Real permitted Egyptian source evaluation.
- Database persistence.
- Scheduling, monitoring, and incremental collection.

EDA and visualization are explicitly deferred.

## 8. Dependencies and Constraints

- DummyJSON availability.
- Python environment and `requests`.
- Filesystem permissions.
- No guaranteed source currency or units.
- Mock reviewer email fields.
- No real commercial market data.

## 9. V1 Documentation and Repository Readiness Criteria

- README accurately describes the implemented pipeline.
- Dedicated documentation links are consistent.
- Data dictionary matches code and exports.
- Mermaid diagrams reflect actual modules.
- Test commands and 227-test result are accurate.
- No source, test, or data artifacts were changed as documentation work.
