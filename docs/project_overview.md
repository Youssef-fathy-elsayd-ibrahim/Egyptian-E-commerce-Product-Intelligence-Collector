# Project Overview

## 1. Project Identity

| Property | Value |
|---|---|
| Project name | Egyptian E-commerce Product Intelligence Collector |
| Category | Data collection and preparation pipeline |
| Current status | Version 1 implemented and locally verified |
| Primary source | DummyJSON public Products API |
| Primary language | Python |
| Main storage formats | JSON and CSV |
| Test framework | Python `unittest` |

## 2. Problem Statement

Public API responses are not automatically suitable for reliable analysis. They
can have nested structures, incomplete optional fields, duplicated identifiers,
type inconsistencies, and undocumented source conditions. The project addresses
this by making collection, validation, cleaning, lineage, quality assessment,
reporting, and export steps explicit and inspectable.

## 3. Project Aim

Create a repeatable local pipeline that collects public product data, preserves
its source representation, identifies accepted and rejected records, cleans a
separate copy of accepted data, measures post-cleaning quality, and exports
analysis-ready CSV datasets.

## 4. Project Objectives

| Objective | Status | Evidence |
|---|---|---|
| Retrieve paginated API data reliably | Implemented | `fetch_products()` and `get_json()` |
| Retry temporary request failures | Implemented | Timeout, connection, and retryable HTTP handling |
| Preserve raw source snapshots | Implemented | `save_raw_data()` |
| Validate snapshot and product structure | Implemented | `validate_snapshot()` |
| Preserve accepted/rejected record separation | Implemented | Validation report and accepted checkpoint |
| Preserve source lineage | Implemented | `source_record_numbers` |
| Clean accepted records without mutating input | Implemented | `deepcopy()` and cleaning tests |
| Track cleaning changes | Implemented | Structured cleaning issues |
| Assess post-cleaning quality | Implemented | `assess_data_quality()` |
| Generate unified quality report | Implemented | `save_quality_report()` |
| Export Products and Reviews CSV | Implemented | `export_analysis_data()` |

## 5. Stakeholders and Actors

| Actor | Relationship |
|---|---|
| Maintainer/developer | Runs and maintains the pipeline. |
| Data analyst | Consumes the exported CSV datasets as a conceptual downstream actor. |
| Reviewer/evaluator | Inspects implementation, tests, documentation, and artifacts. |
| DummyJSON API | External source of mock product data. |

The data analyst and downstream consumer are conceptual actors in Version 1.
The project does not include an application UI or an established consumer
system.

## 6. Scope

### Implemented in Version 1

- API pagination and retry behavior.
- Timestamped raw JSON snapshots.
- Snapshot, record, and nested validation.
- Accepted and rejected record separation.
- Accepted-record checkpoints.
- Text and tag cleaning.
- Cleaning issue reports.
- Data-quality assessment.
- Unified JSON quality reports.
- Products and Reviews CSV exports.
- Unit-test coverage.

### Out of Scope

- A relational database or ORM.
- A dashboard or web application.
- A machine-learning model.
- Exploratory data analysis.
- Verified Egyptian market data.
- Sales, revenue, conversion, or profitability data.

### Deferred to Version 2

- EDA and statistics.
- Analytical visualizations.
- Dashboard or BI integration.
- Real permitted Egyptian data sources.
- Scheduling or monitoring.
- Incremental collection.
- Database or warehouse storage.

## 7. Assumptions and Constraints

- DummyJSON is assumed to be permitted for development and testing.
- The API response is expected to contain a product array and pagination metadata.
- The project is intended for local execution.
- The source currency and unit measurements are not assumed.
- Mock `reviewerEmail` values require careful handling before publication.
- Output filenames use UTC timestamps and microseconds.
- No deployment, authentication, or service-level target is implemented.

## 8. Expected Outcomes

### Technical outcomes

- One immutable raw snapshot per collection run.
- An inspectable accepted checkpoint.
- A cleaned JSON dataset with record lineage.
- A unified quality report connecting validation, cleaning, and quality.
- Separate CSV datasets for products and reviews.
- Automated unit tests covering major modules.

### Business outcomes

Version 1 enables future catalog, brand, price, availability, and review
analysis, but it does not claim that these analyses describe the Egyptian market.
Measured commercial outcomes require real source data and additional business
systems.
