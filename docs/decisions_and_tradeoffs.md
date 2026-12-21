# Design Decisions and Trade-offs

## ADR-001: Use DummyJSON as the Initial Source

- **Status:** Adopted
- **Context:** The project needs a stable public JSON product source for development.
- **Decision:** Use DummyJSON's Products API.
- **Advantages:** Public access, structured JSON, pagination, no API key.
- **Disadvantages:** Simulated data and no verified Egyptian market representativeness.
- **Consequences:** The project must state that it does not measure real market data.

## ADR-002: Paginate with `limit` and `skip`

- **Status:** Adopted
- **Context:** `fetch_products()` needs the complete available product set.
- **Decision:** Request 50 records per page and advance `skip` by page length.
- **Advantages:** Direct, stateless, and testable.
- **Disadvantages:** Assumes the API returns the declared `total` and stable page IDs.
- **Consequences:** The pipeline verifies the final collected count against `total`.

## ADR-003: Retry with a Session

- **Status:** Adopted
- **Context:** HTTP calls may fail temporarily.
- **Decision:** Use `requests.Session`, timeout 20 seconds, four total attempts,
  Retry-After parsing, and additive-jitter exponential backoff.
- **Advantages:** Connection reuse and centralized retry behavior.
- **Disadvantages:** Random backoff is not fully deterministic and live retries add delay.
- **Consequences:** Retry behavior is unit-tested using mocks.

## ADR-004: Preserve Raw JSON

- **Status:** Adopted
- **Context:** Cleaning can remove or alter source evidence.
- **Decision:** Store timestamped raw snapshots unchanged.
- **Advantages:** Reprocessing and auditability.
- **Disadvantages:** Disk storage grows with collection runs.
- **Consequences:** Raw and processed data are separate.

## ADR-005: Separate Accepted and Rejected Records

- **Status:** Adopted
- **Context:** Individual critical validation failures should not invalidate the whole snapshot.
- **Decision:** Accept valid records, reject records with critical errors, and retain
  both in the validation report.
- **Trade-off:** No dedicated rejected-record JSON file is implemented.
- **Consequences:** Accepted records can proceed to cleaning; rejected records remain in memory/report contexts.

## ADR-006: Preserve Source Record Lineage

- **Status:** Adopted
- **Context:** Filtering records can shift array positions.
- **Decision:** Carry one-based source record numbers through the accepted checkpoint,
  cleaned dataset, quality report, and product order.
- **Advantages:** Traceability to raw snapshots.
- **Trade-offs:** Record position is one-based and snapshot-specific.

## ADR-007: Use Deep-Copy Cleaning

- **Status:** Adopted
- **Context:** Cleaning nested structures must not mutate the raw/accepted object.
- **Decision:** Use `deepcopy()` in `clean_product_text_fields()`.
- **Advantages:** Input preservation and nested independence.
- **Disadvantages:** Additional memory use is small for the current dataset size.

## ADR-008: Normalize Missing Brand to `None`

- **Status:** Adopted
- **Context:** The observed source omits brands for many products.
- **Decision:** Add or normalize brand to `None` and record a cleaning issue.
- **Advantages:** Consistent optional-value representation.
- **Disadvantages:** It changes missing-key representation in processed output.
- **Consequences:** The completeness and type checks treat `None` as allowed for brand.

## ADR-009: Preserve Duplicate Tags

- **Status:** Adopted
- **Context:** Duplicate tags can be detected after trimming.
- **Decision:** Retain duplicate cleaned tags and record a warning.
- **Advantages:** Avoids silently changing source cardinality.
- **Disadvantages:** CSV consumers may need de-duplication for analysis.
- **Consequences:** No duplicate-tag removal is implemented.

## ADR-010: Separate Validation, Cleaning, and Quality

- **Status:** Adopted
- **Context:** Rejected records, cleaning changes, and quality failures have different meanings.
- **Decision:** Represent each stage as a separate module/report section.
- **Advantages:** Clear audit trail and precise failure semantics.
- **Disadvantages:** More files and metadata than a monolithic pipeline.

## ADR-011: Unified Quality Report

- **Status:** Adopted
- **Context:** Results otherwise remain in separate in-memory structures.
- **Decision:** Save validation, cleaning, and post-cleaning quality content in one JSON report.
- **Advantages:** Traceable stage evidence.
- **Disadvantages:** Report can contain duplicated issue detail.

## ADR-012: Standard-Library CSV Export

- **Status:** Adopted
- **Context:** Version 1 needs reusable, testable CSV output.
- **Decision:** Use `csv.DictWriter` and UTF-8-sig with separate product/review files.
- **Advantages:** No transformation framework dependency and clear schemas.
- **Disadvantages:** CSV has no nested type semantics.
- **Consequences:** List fields are JSON-serialized and dimensions/meta fields are flattened.

## ADR-013: No Weighted Quality Score

- **Status:** Adopted
- **Context:** Quality dimensions have different meanings and no stakeholder weighting was defined.
- **Decision:** Use passed/failed check counts and issue lists without a weighted score.
- **Advantages:** Transparent and mechanically reproducible.
- **Disadvantages:** No single overall quality grade.

## ADR-014: Defer EDA and Visualization

- **Status:** Adopted
- **Context:** Version 1 is a collection/preparation pipeline.
- **Decision:** Do not implement EDA, dashboards, or advanced analytics.
- **Advantages:** Keeps the scope focused on acquisition and data quality.
- **Disadvantages:** Business impact remains potential rather than measured.
