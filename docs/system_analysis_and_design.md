# System Analysis and Design

## 1. Introduction

This document describes the analyzed problem and the implemented local system for
collecting, validating, cleaning, assessing, reporting, and exporting product data.

## 2. Existing Problem

An API response alone does not establish that:

- the complete collection was retrieved;
- every record has a valid structure;
- identifiers are unique;
- nested values are intact;
- text formatting is consistent;
- source record lineage is preserved; or
- a downstream consumer can use the response safely.

## 3. Proposed and Implemented System

The implementation uses a modular filesystem-based pipeline. It has no database
and no web service. It orchestrates Python functions and writes JSON/CSV artifacts.

## 4. System Aim and Objectives

The system aims to make each preparation stage observable and reproducible. Its
objectives are:

- retrieve and complete paginated API collection;
- preserve raw source data;
- reject structurally invalid records;
- retain accepted records and original positions;
- clean selected fields without mutating source objects;
- measure post-cleaning quality;
- export one flat product dataset and one review dataset.

## 5. Business and Technical Needs

### Technical needs

- HTTP resilience.
- JSON loading and validation.
- Typed and nested data checks.
- Traceable transformations.
- Persistent outputs.
- Automated unit testing.

### Business needs

The resulting artifacts can support future catalog, category, brand, price,
availability, and review analysis. These are potential uses, not verified
Egyptian market findings.

## 6. Functional Scope

### Implemented use cases

- Collect product pages.
- Save and reload raw snapshots.
- Validate structure and records.
- Save accepted checkpoints.
- Clean accepted records.
- Save cleaned datasets.
- Assess quality.
- Save unified reports.
- Export CSV datasets.

### Not implemented

- Database operations.
- Authentication.
- Scheduling.
- Incremental synchronization.
- EDA or dashboards.
- Real Egyptian source integration.

## 7. Non-Functional Considerations

- Modularity and maintainability.
- Data provenance and lineage.
- Readability and Unicode preservation.
- UTC timestamped artifacts.
- Explicit exception handling.
- Testability through dependency injection and pure helpers.

No formal throughput, latency, availability, or security SLA is implemented.

## 8. Actors and Stakeholders

| Actor | Use |
|---|---|
| Developer/operator | Starts pipeline, checks logs, inspects artifacts. |
| Data analyst | Conceptually consumes CSV exports. |
| Reviewer | Evaluates requirements, implementation, tests, and documentation. |
| External API | Provides simulated product records. |

## 9. Use Cases

| ID | Use Case | Actor | Preconditions | Main Flow | Alternative Flow | Postcondition | Status |
|---|---|---|---|---|---|---|---|
| UC-01 | Collect products | Operator | Network access | Create session; paginate; return all products | Temporary failure triggers retry | Raw snapshot can be saved | Implemented |
| UC-02 | Preserve raw snapshot | Pipeline | Collection complete | Generate UTC timestamp and save JSON | Request failure stops collection | Raw artifact exists | Implemented |
| UC-03 | Validate snapshot | Pipeline | Raw snapshot loaded | Validate metadata and records | Fatal structure error raises `ValueError` | Accepted/rejected lists produced | Implemented |
| UC-04 | Save accepted checkpoint | Pipeline | Validation complete | Save accepted records and source positions | Storage error raises | Validated checkpoint exists | Implemented |
| UC-05 | Clean accepted records | Pipeline | Checkpoint loaded | Deep-copy and clean text/tags | Unsupported values are preserved or normalized and reported | Cleaned list plus issues returned | Implemented |
| UC-06 | Assess quality | Pipeline | Cleaned dataset loaded | Run seven checks | Failed checks remain in report | Quality report available | Implemented |
| UC-07 | Export analysis data | Pipeline | Cleaned dataset loaded | Write products and reviews CSV | Export validation error raises | Two timestamp-matched CSV files exist | Implemented |
| UC-08 | Explore or visualize data | Analyst | CSV export exists | External tooling may be used | Not implemented by repository | Conceptual only | Deferred |

## 10. System Constraints

- DummyJSON is a mock source.
- Python and filesystem paths are required.
- No API key or authentication is implemented.
- Data quality is descriptive rather than financially weighted.
- CSV is the only analysis export format.
- SQLite and EDA are not implemented.

## 11. Assumptions

- `requests.Session()` can access DummyJSON.
- API pagination uses `limit` and `skip`.
- Snapshot metadata is internally consistent.
- UTC timestamps include a `Z` suffix or timezone awareness.
- Reviewer email fields are mock data.

## 12. Input and Output Analysis

| Area | Input | Output |
|---|---|---|
| Collection | API endpoint and pagination parameters | Product list |
| Raw storage | Products and source URL | Raw JSON snapshot |
| Validation | Raw snapshot | Accepted/rejected records and issues |
| Accepted storage | Accepted records and source positions | Accepted checkpoint |
| Cleaning | Accepted records | Cleaned products and cleaning issues |
| Quality | Cleaned dataset | Quality summary, metrics, checks, and issues |
| Reporting | Stage results | Unified JSON report |
| Export | Cleaned dataset | Products and Reviews CSV |

## 13. Data Flow Analysis

`main.py` coordinates the flow. Artifact files are reloaded between several
stages, making structure and lineage checks observable rather than relying only
on in-memory objects.

## 14. Failure Scenarios

- Invalid HTTP response or request exception.
- Invalid JSON or unexpected JSON root.
- Empty page during pagination.
- Snapshot structural mismatch.
- Accepted checkpoint integrity mismatch.
- Cleaned dataset integrity mismatch.
- Quality check failures.
- Invalid export structure.
- File-system errors.

## 15. Exception and Recovery Behavior

The API client retries timeout, connection, and selected retryable HTTP status
codes. The pipeline catches request, JSON/validation, file, key, and type errors
in `main()` and logs the failure. There is no automatic rerun or resume mechanism.

## 16. Current Limitations

- No real Egyptian source.
- No database or scheduled execution.
- No weighted quality score.
- No separate rejected-record file.
- No built-in EDA or visualization.
- No machine-learning or market-impact claims.
