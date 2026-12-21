# Project Backlog

## Completed

| ID | Task | Description | Priority | Status | Version | Dependencies | Acceptance Criteria |
|---|---|---|---|---|---|---|---|
| C-001 | Implement API collection | Paginated DummyJSON collection | P0 | Completed | V1 | `requests` | All API pages collected or collection stops on explicit failure |
| C-002 | Implement retry handling | Timeout, connection, HTTP status, Retry-After | P0 | Completed | V1 | API client | Unit tests cover retries |
| C-003 | Preserve raw snapshots | Separate immutable JSON artifact | P0 | Completed | V1 | Storage module | Raw snapshot exists with metadata |
| C-004 | Implement validation | Snapshot and record checks | P0 | Completed | V1 | Raw snapshot | Accepted/rejected records returned |
| C-005 | Implement accepted checkpoints | Save validation lineage | P0 | Completed | V1 | Validator | Accepted JSON and source positions exist |
| C-006 | Implement cleaning | Text, brand, and tag cleaning | P0 | Completed | V1 | Accepted checkpoint | Deep-copy cleaning and issues produced |
| C-007 | Implement quality assessment | Seven quality checks | P0 | Completed | V1 | Cleaned dataset | Summary, metrics, checks, and issues produced |
| C-008 | Implement unified report | Combine stage results | P0 | Completed | V1 | Validation, cleaning, quality | JSON report saved |
| C-009 | Implement CSV export | Products and reviews exports | P0 | Completed | V1 | Cleaned dataset | Two exact-schema CSV files saved |
| C-010 | Add unit tests | Modules and edge cases | P0 | Completed | V1 | unittest | 227 tests pass |

## Remaining V1 Work

| ID | Task | Description | Priority | Status | Version | Dependencies | Acceptance Criteria |
|---|---|---|---|---|---|---|---|
| V1-001 | Add `main()` integration test | Verify orchestration with mocks and temporary files | P1 | Proposed | V1 | Existing modules | Normal and handled-failure flows covered |
| V1-002 | Add separate rejected-record artifact | Persist validation rejections | P1 | Proposed | V1 | Validator/storage | Rejection count and record positions are inspectable |
| V1-003 | Add quality report schema tests | Verify unified JSON structure | P1 | Proposed | V1 | Storage/report design | Required top-level sections and metadata tested |
| V1-004 | Add live smoke run | Verify real permitted API collection | P2 | Proposed | V1 | Network availability | Snapshot and downstream outputs complete |

## Deferred to V2

| ID | Task | Description | Priority | Status | Version | Dependencies | Acceptance Criteria |
|---|---|---|---|---|---|---|---|
| V2-001 | EDA | Exploratory analysis of cleaned exports | P1 | Proposed | V2 | Cleaned exports | Reproducible analysis and documented findings |
| V2-002 | Statistics and visualizations | Summaries and charts | P1 | Proposed | V2 | EDA | Clearly labelled visuals |
| V2-003 | Dashboard | User-facing reporting | P2 | Proposed | V2 | Metrics and stable source | Public or internal dashboard specification met |
| V2-004 | Real Egyptian source | Add permitted representative data | P0 | Proposed | V2 | Source evaluation | Source contracts and limitations documented |
| V2-005 | Database storage | SQLite or another database | P1 | Proposed | V2 | Source model | Migration, loading, and query tests pass |
| V2-006 | Scheduling | Repeat collection on a schedule | P2 | Proposed | V2 | Stable execution environment | Documented schedule and run logs |
| V2-007 | Monitoring | Detect stale or failed runs | P2 | Proposed | V2 | Scheduling/reporting | Alerts and recovery evidence |
| V2-008 | Incremental collection | Avoid/track unchanged records | P2 | Proposed | V2 | Stable product identifiers | Incremental correctness tests |

## Longer-Term Opportunities

- Warehouse integration.
- Multiple permitted product sources.
- Source abstraction and schema adapters.
- Historical product snapshots.
- Change detection and alerting.
- Stronger PII handling for public exports.
- Explicit quality score with stakeholder-approved weights.

These items are proposals, not accepted implementation commitments.
