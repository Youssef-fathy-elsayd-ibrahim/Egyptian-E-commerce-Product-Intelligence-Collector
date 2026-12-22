<h1 align="center">
  Egyptian E-commerce Product Intelligence Collector
</h1>

<p align="center">
  <img
    src="assets/images/Egyptian E-Commerce Data Pipeline Showcase.png"
    alt="Egyptian E-commerce Product Intelligence Collector - Project Cover"
    width="700"
  />
</p>

## Project Overview

The Egyptian E-commerce Product Intelligence Collector is a Python implementation
of a reproducible product-data collection and preparation pipeline.

Version 1 retrieves paginated product records from the public DummyJSON Products
API, preserves raw JSON snapshots, validates and separates accepted/rejected
records, cleans accepted text and tag fields, preserves source lineage, assesses
post-cleaning quality, creates a unified quality report, and exports Products and
Reviews CSV files.

**Data limitation:** DummyJSON is a simulated or mock API. This project does not
currently collect verified Egyptian market data and must not be presented as a
source of real Egyptian prices, availability, sales, or consumer behavior.

## Project Status

**Status:** Version 1 implemented and locally verified.

- API collection, retries, pagination, logging, raw snapshots, validation,
  accepted/rejected records, cleaning, checkpoint storage, post-cleaning quality
  assessment, unified reporting, and CSV export are implemented.
- The repository test suite contains 227 tests and passes.
- Exploratory analysis, statistical analysis, visualization, dashboards, and
  real-market data integration are deferred to Version 2.

## Project Aim

Build a maintainable, auditable pipeline that turns a mock public API response
into traceable JSON datasets and reusable CSV exports while documenting data
quality and source limitations.

## Key Features

- Paginated collection using `limit` and `skip`.
- Session-based HTTP requests with timeout and retry handling.
- Retry-After support for HTTP-date and seconds formats.
- Raw JSON snapshot preservation.
- Snapshot and product validation with accepted/rejected record separation.
- Accepted-record checkpoint files with original source record numbers.
- Deep-copy cleaning for selected text and tag fields.
- Seven explicit post-cleaning quality checks.
- Unified validation, cleaning, and quality reporting.
- Separate Products and Reviews CSV exports.
- UTF-8 logging and UTF-8 BOM CSV files.

## Architecture Overview

```mermaid
flowchart LR
    A[Developer or operator] --> B[src/main.py]
    B --> C[src/api_client.py]
    C --> D[DummyJSON Products API]
    D --> C
    C --> B
    B --> E[src/storage.py]
    E --> F[data/raw/]
    F --> G[src/data_loader.py]
    G --> H[src/data_validator.py]
    H --> I[data/validated/]
    I --> J[src/data_cleaner.py]
    J --> K[data/processed/]
    K --> L[src/data_loader.py]
    L --> M[src/data_quality.py]
    M --> N[data/reports/]
    K --> O[src/data_exporter.py]
    O --> P[data/exports/products CSV]
    O --> Q[data/exports/reviews CSV]
    R[src/logger_config.py] --> S[logs/collector.log]
```

## End-to-End Pipeline

1. Start one API session and collect all pages.
2. Retry temporary timeout, connection, and selected HTTP failures.
3. Save the original collection as a timestamped raw JSON snapshot.
4. Load and inspect the snapshot.
5. Validate snapshot structure and individual products.
6. Save accepted records and source record numbers in a validated checkpoint.
7. Load the checkpoint and clean a deep copy of accepted products.
8. Save the cleaned JSON dataset.
9. Reload and structurally validate the cleaned dataset.
10. Run seven post-cleaning quality checks.
11. Save a unified data quality report.
12. Export Products and Reviews CSV files.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| HTTP client | `requests` |
| JSON and CSV storage | Python standard library |
| Logging | Python `logging` |
| Testing | Python `unittest` |
| API data source | DummyJSON Products API |
| IDE integration | VS Code debug configuration |

Pandas, NumPy, and supporting packages are present in `requirements.txt`, but
Version 1 processing and export logic is implemented with Python standard-library
and project modules, not Pandas.

## Project Structure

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
│   ├── business_metrics_and_impact.md
│   ├── decisions_and_tradeoffs.md
│   ├── testing_strategy.md
│   ├── plan.md
│   └── backlog.md
├── logs/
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
├── requirements.txt
└── README.md
```

## Data Source and Data Limitations

The pipeline uses `https://dummyjson.com/products`. DummyJSON returns mock
product, review, and metadata values. The project does not verify the price
currency or weight/dimension units.

The implementation does not claim to provide real Egyptian market intelligence.
It demonstrates collection, validation, cleaning, quality assessment, lineage,
reporting, and export techniques.

## Validation and Quality

The pipeline distinguishes:

- **Validation issues:** record-level pre-cleaning errors and warnings.
- **Cleaning issues:** trimming, missing-brand normalization, and tag changes.
- **Data-quality issues:** post-cleaning failures from seven explicit checks.

The quality checks are:

1. `required_fields_completeness`
2. `expected_data_types`
3. `value_validity`
4. `unique_product_ids`
5. `stock_availability_consistency`
6. `nested_integrity`
7. `lineage_integrity`

See [data_dictionary.md](docs/data_dictionary.md) and
[testing_strategy.md](docs/testing_strategy.md).

## Output Artifacts

| Artifact | Location |
|---|---|
| Raw snapshots | `data/raw/` |
| Accepted checkpoints | `data/validated/` |
| Cleaned datasets | `data/processed/` |
| Unified reports | `data/reports/` |
| Product CSV | `data/exports/products_<timestamp>.csv` |
| Review CSV | `data/exports/reviews_<timestamp>.csv` |
| Console and file logs | `logs/collector.log` |

The review export contains `reviewerEmail`. It should be reviewed before public
release because it may contain email-like personal information, even though the
current source is mock data.

## Installation

Run commands from the project root on Windows.

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

No API key is implemented or required by the current DummyJSON integration.

## Running the Project

The VS Code launch configuration executes `python -m src.main` or `python app.py`.

From the terminal:

```powershell
python -m src.main
```

This performs live API collection and writes artifacts. It does not run tests.

## Running Tests

Run the complete unit test suite without starting the collection pipeline:

```powershell
python -m unittest discover -s tests -v
```

The verified repository suite contains **227 tests** and passes.

## Known Limitations

- DummyJSON data is simulated.
- No real Egyptian marketplace, sales, or revenue data is collected.
- No currency or unit conversions are implemented.
- No database or dashboard is implemented.
- Rejected records are retained in the validation report in memory, but no
  separate rejected-record JSON artifact is currently saved.
- The quality report is descriptive; no weighted quality score is implemented.
- EDA, statistical analysis, visualization, and BI outputs are deferred to
  Version 2.

## Version 2 Roadmap

Potential Version 2 work includes:

- exploratory data analysis;
- statistics and visualizations;
- real permitted Egyptian data-source evaluation;
- database persistence;
- scheduled collection;
- monitoring and alerting;
- API and source abstraction improvements.

These items are proposals, not implemented features.

## Documentation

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

## Conclusion

This project demonstrates a complete local Version 1 data-acquisition and
preparation workflow. It provides traceable raw and processed artifacts and
separates collection, validation, cleaning, quality assessment, reporting, and
export responsibilities.
