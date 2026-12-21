# Business Metrics and Impact

## A. Business Context

Version 1 creates structured product records and data-quality evidence. Potential
future users could apply the data to:

- catalog management;
- product and brand comparison;
- category monitoring;
- price and discount analysis;
- availability monitoring;
- review analysis;
- missing-data monitoring;
- pipeline and data-quality reporting.

These are hypothetical use cases. No business findings or Egyptian market
conclusions are implemented.

## B. Business Needs

| Need category | Potential need | Version 1 support |
|---|---|---|
| Operational | Repeatable collection and artifacts | Implemented |
| Data quality | Detect missing, invalid, inconsistent, and duplicate values | Implemented |
| Catalog analysis | Product/category/brand dimensions | Candidate from exports |
| Analytical | Trends and distributions | Not implemented |
| Reporting | Unified quality and CSV outputs | Implemented |
| Integration | Database or scheduled workflows | Deferred |

## C. Metrics Dictionary

### Operational metrics

| Metric | Definition | Formula | Required fields | Current availability | Limitation |
|---|---|---|---|---|---|
| Total records collected | Raw product count | `record_count` | Raw metadata | Implemented | Mock source |
| Acceptance count | Validated records accepted | Length of accepted records | Validation report | Implemented | In-memory plus checkpoint |
| Rejection count | Records with critical validation errors | Length of rejected records | Validation report | Implemented | No separate artifact |
| Acceptance rate | Accepted share of raw records | Accepted / total | Validation summary | Calculable | Raw validation still required |
| Cleaning issue count | Cleaning actions/issues | `len(cleaning_issues)` | Cleaning report | Implemented | Not all issues are quality failures |
| Quality issue count | Post-cleaning issues | `len(issues)` | Quality report | Implemented | Error-only |
| Checks passed | Quality checks with `passed` status | Count checks | Quality report | Implemented | No weighted score |
| Products CSV rows | Exported product count | CSV row count | Product export | Implemented | No external analytics |
| Reviews CSV rows | Exported review count | CSV row count | Review export | Implemented | Mock reviews |

### Catalog metrics

| Metric | Definition | Formula | Required fields | Current availability | Limitation |
|---|---|---|---|---|---|
| Product count | Number of products | Row count | `id` | Descriptive | Snapshot-specific |
| Product category distribution | Products by category | Group count | `category` | Descriptive | No EDA output |
| Brand coverage | Products with brand | Non-missing brand count | `brand` | Descriptive | Missing brand normalizes to `None` |
| Missing brand rate | Missing brand share | Missing brand / products | `brand` | Descriptive | Not calculated by pipeline |
| Availability distribution | Count by status | Group count | `availabilityStatus` | Descriptive | Source status, mock data |
| Price range | Minimum and maximum price | `min(price)`, `max(price)` | `price` | Descriptive | Currency unspecified |
| Price average/median | Price statistics | Mean/median | `price` | Descriptive | Currency unspecified |
| Discount distribution | Distribution of discount percentages | Source field aggregation | `discountPercentage` | Descriptive | No EDA output |
| Rating distribution | Distribution of product ratings | Group/statistics | `rating` | Descriptive | Mock source |
| Review volume | Reviews per product | Count nested reviews | `reviews` or review export | Descriptive | Pipeline exports only |
| Average review rating | Mean review rating | Mean of review ratings | `reviews[].rating` | Candidate | Not exported as a derived field |

## D. Business Impact

### Actual technical value

- Repeatable collection through a versioned pipeline.
- Raw source preservation for audit and reprocessing.
- Validation before cleaning.
- Record-level traceability and source positions.
- Auditable cleaning issues.
- Post-cleaning quality metrics.
- Reusable Products and Reviews CSV exports.

### Potential business impact

The pipeline could reduce manual data preparation work and improve catalog
review processes if it were connected to a genuine and permitted source.
Such benefits are hypotheses rather than measured outcomes.

### Metrics not supported

Version 1 cannot estimate:

- revenue;
- profit;
- cost savings;
- sales growth;
- conversion;
- market share;
- consumer behavior;
- Egyptian-market demand.

Those outcomes require real transactional data, sales history, consented
customer data, and a representative source.
