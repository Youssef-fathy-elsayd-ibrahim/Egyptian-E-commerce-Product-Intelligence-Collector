# Data Dictionary - Egyptian E-commerce Product Intelligence Collector

## 1. Document Purpose

This document describes the actual schemas, validation rules, cleaning behavior,
quality checks, report structure, and exported data formats implemented by the
project.

It is intended for developers, data analysts, and technical reviewers. It
distinguishes:

- source fields returned by DummyJSON;
- fields and metadata created by the pipeline;
- cleaned or standardized values;
- validation, cleaning, and data quality results; and
- analysis-ready CSV exports.

Only implemented behavior is described as implemented.

---

## 2. Data Source and Limitations

| Property | Description |
|---|---|
| Source name | DummyJSON |
| Source type | Public REST API |
| Endpoint | `https://dummyjson.com/products` |
| HTTP method | GET |
| Response format | JSON |
| Pagination parameters | `limit`, `skip` |
| Collection limit | 50 records per request in the current main pipeline |

### Source limitations

- DummyJSON provides simulated or mock product data.
- Its records must not be presented as actual Egyptian e-commerce market data.
- Product prices do not have an explicitly documented project currency.
- Weight and dimension units are not established by the project.
- Product brands, categories, descriptions, prices, and availability values are
  source-provided and are not independently verified.
- Product IDs are identifiers within the DummyJSON source and are not assumed to
  be globally unique across another source.
- A duplicate title does not necessarily represent a duplicate product.
- Missing brand values are allowed and are common in the observed source data.
- `reviewerEmail` is mock source data in DummyJSON, but it is still included in
  the current review export. It should be reviewed before any public release or
  publication of the exported data.

---

## 3. Pipeline Data Layers

The pipeline uses separate directories and artifact types.

| Layer | Location | Implemented purpose |
|---|---|---|
| Raw snapshot | `data/raw/` | Preserve the original API records and collection metadata. |
| Accepted checkpoint | `data/validated/` | Preserve records accepted by product-level validation before cleaning. |
| Cleaned dataset | `data/processed/` | Store the deep-copied cleaned products and cleaning metadata. |
| Unified quality report | `data/reports/` | Combine validation, cleaning, and post-cleaning quality assessment. |
| Analysis-ready exports | `data/exports/` | Export flattened products and review records as CSV. |

The raw snapshot is never overwritten by cleaning or transformation.

### 3.1 Raw Snapshot

`save_raw_data()` writes a UTF-8 JSON object to:

```text
data/raw/products_YYYYMMDDTHHMMSS_ffffffZ.json
```

The timestamp is generated in UTC and uses microseconds.

Top-level structure:

```json
{
  "metadata": {},
  "products": []
}
```

Raw metadata fields:

| Field | Data type | Description |
|---|---|---|
| `source_url` | String | API endpoint used for collection. |
| `collected_at_utc` | String | UTC collection timestamp in ISO 8601 form with a `Z` suffix. |
| `record_count` | Integer | Number of products in `products`. |

No raw cleaning or transformation is applied by `save_raw_data()`.

### 3.2 Accepted Checkpoint

`save_accepted_records()` writes a UTF-8 JSON checkpoint to:

```text
data/validated/accepted_products_YYYYMMDDTHHMMSS_ffffffZ.json
```

Top-level structure:

```json
{
  "metadata": {},
  "products": []
}
```

Accepted checkpoint metadata fields:

| Field | Data type | Description |
|---|---|---|
| `source_url` | String | Source URL inherited from the raw snapshot. |
| `raw_snapshot_file` | String | Filename of the source raw snapshot. |
| `raw_collected_at_utc` | String | Collection timestamp inherited from the raw snapshot. |
| `checkpoint_created_at_utc` | String | UTC timestamp when the checkpoint was created. |
| `raw_record_count` | Integer | Raw snapshot product count. |
| `accepted_record_count` | Integer | Number of accepted products. |
| `source_record_numbers` | Array of integers | Original one-based positions of accepted products in the raw snapshot. |
| `validation_rules_version` | String | Current checkpoint value: `1.0`. |

The `products` array contains the accepted source dictionaries before cleaning.

### 3.3 Cleaned Dataset

`save_cleaned_data()` writes a UTF-8 JSON dataset to:

```text
data/processed/cleaned_products_YYYYMMDDTHHMMSS_ffffffZ.json
```

Top-level structure:

```json
{
  "metadata": {},
  "products": []
}
```

Cleaned-dataset metadata fields:

| Field | Data type | Description |
|---|---|---|
| `source_url` | String | Inherited source URL. |
| `raw_snapshot_file` | String | Source raw snapshot filename. |
| `accepted_checkpoint_file` | String | Accepted checkpoint filename. |
| `raw_collected_at_utc` | String | Raw collection timestamp. |
| `checkpoint_created_at_utc` | String | Accepted checkpoint creation timestamp. |
| `cleaned_at_utc` | String | UTC cleaning timestamp. |
| `raw_record_count` | Integer | Raw product count. |
| `accepted_record_count` | Integer | Accepted product count. |
| `cleaned_record_count` | Integer | Number of cleaned products. |
| `cleaning_issue_count` | Integer | Number of cleaning issues found. |
| `source_record_numbers` | Array of integers | Original one-based positions of products in the raw snapshot. |
| `validation_rules_version` | String | Validation rules version inherited from the checkpoint. |
| `cleaning_rules_version` | String | Current cleaned-dataset value: `1.0`. |

The `products` array contains independent cleaned copies. Nested `meta`,
`dimensions`, `reviews`, and other nested objects are deep-copied by the cleaner.

Cleaning details are not stored inside the cleaned dataset. They are stored in
the cleaning section of the unified quality report.

### 3.4 Unified Data Quality Report

`save_quality_report()` writes a UTF-8 JSON report to:

```text
data/reports/data_quality_report_YYYYMMDDTHHMMSS_ffffffZ.json
```

The report has this top-level structure:

```json
{
  "report_metadata": {},
  "pipeline_metadata": {},
  "validation": {},
  "cleaning": {},
  "data_quality": {}
}
```

| Section | Implemented content |
|---|---|
| `report_metadata` | `report_type`, `report_version`, and the UTC `generated_at_utc` timestamp added by the storage function. |
| `pipeline_metadata` | Filenames and timestamps linking the raw, accepted, and cleaned artifacts, plus validation and cleaning rule versions. |
| `validation` | Validation summary and validation issues. |
| `cleaning` | Cleaning summary and structured cleaning issues. |
| `data_quality` | Post-cleaning summary, metrics, check results, and data-quality issues. |

The `report_metadata.report_type` is
`unified_data_quality_report`. The report version and pipeline rule versions are
`1.0`.

### 3.5 Analysis-Ready Exports

`export_analysis_data()` writes two CSV files to `data/exports/`:

```text
products_YYYYMMDDTHHMMSS_ffffffZ.csv
reviews_YYYYMMDDTHHMMSS_ffffffZ.csv
```

Both filenames use the same export timestamp. Files are written with UTF-8 BOM
encoding (`utf-8-sig`) and CSV newline handling.

---

## 4. Source Dataset Schema

The following fields describe the original DummyJSON product objects. Presence,
types, and business meaning are not guaranteed for every future API response.

### 4.1 Product Fields

| Field | Source data type | Validation or handling |
|---|---|---|
| `id` | Integer | Must be a positive integer and unique within snapshot validation. |
| `title` | String | Required as a non-empty string in validation. |
| `description` | String | Optional at the validator level; unexpected non-string values produce a warning. |
| `category` | String | Required as a non-empty string in validation. |
| `price` | Number | Required and must be numeric and non-negative. |
| `discountPercentage` | Number | Warning if not a finite number from 0 through 100. |
| `rating` | Number | Warning if not a finite number from 0 through 5. |
| `stock` | Integer | Warning if not a non-negative integer. |
| `tags` | Array | Warning if not a list of strings. |
| `brand` | String or `null`/missing | Optional. Missing and blank brand values are normalized to `null` by cleaning. |
| `sku` | String | Warning if missing or blank; cleaning trims surrounding whitespace. |
| `weight` | Number | Warning if not positive in the validator. |
| `dimensions` | Object | Nested width, height, and depth validation. |
| `warrantyInformation` | String | Unexpected non-string values produce a warning. |
| `shippingInformation` | String | Unexpected non-string values produce a warning. |
| `availabilityStatus` | String | Known values are `In Stock`, `Low Stock`, and `Out of Stock`; consistency with stock is checked. |
| `reviews` | Array of objects | Nested review validation is applied. |
| `returnPolicy` | String | Unexpected non-string values produce a warning. |
| `minimumOrderQuantity` | Integer | Warning if not a positive integer. |
| `meta` | Object | Nested metadata validation. |
| `images` | Array of strings | Warning if not a list containing valid HTTPS URLs. |
| `thumbnail` | String | Warning if not a valid HTTPS URL. |

`brand` is the only source field that the current cleaner automatically adds
when it is absent. Other missing fields are not added merely because they are
missing.

### 4.2 Dimensions

| Field | Source data type |
|---|---|
| `dimensions.width` | Number |
| `dimensions.height` | Number |
| `dimensions.depth` | Number |

Validation requires each value to be a positive finite number. The source does
not establish the unit of measurement.

### 4.3 Product Metadata

| Field | Source data type | Handling |
|---|---|---|
| `meta.createdAt` | String | Must be parseable as a timezone-aware UTC timestamp in snapshot validation. |
| `meta.updatedAt` | String | Must be parseable as UTC; it should not precede `createdAt`. |
| `meta.barcode` | String | Preserved as text during cleaning; no fixed length is imposed. |
| `meta.qrCode` | String / URL | Must be a valid HTTPS URL in snapshot validation. |

### 4.4 Product Reviews

| Field | Source data type | Handling |
|---|---|---|
| `rating` | Integer | Snapshot validation requires an integer from 1 through 5. |
| `comment` | String | Nested review text. |
| `date` | String | Snapshot validation requires a timezone-aware UTC timestamp. |
| `reviewerName` | String | Nested review text. |
| `reviewerEmail` | String | Email-like mock value; exported unchanged by the review CSV. |

---

## 5. Cleaning and Standardization Rules

Cleaning starts only after snapshot validation and operates on accepted
records. `clean_product_text_fields()` creates a deep copy and does not mutate
the original product dictionary.

### 5.1 Implemented Text Cleaning

| Field or data | Implemented rule |
|---|---|
| `title` | Remove leading and trailing whitespace if the value is a string. |
| `description` | Remove leading and trailing whitespace if the value is a string. |
| `category` | Remove leading and trailing whitespace if the value is a string. |
| `sku` | Remove leading and trailing whitespace if the value is a string. |
| `brand` | Trim surrounding whitespace; normalize a whitespace-only string to `None`. |
| Missing `brand` | Add `brand: None` to the cleaned copy and record a cleaning issue. |
| Internal whitespace | Preserved. |
| Capitalization and punctuation | Preserved. |

The cleaner does not lowercase text, apply title case, translate text, rewrite
category names, or remove punctuation.

Unexpected non-string values in `title`, `description`, `category`, `sku`, or
`brand` are preserved. A cleaning issue is recorded for unexpected text types.
`None` in `title`, `description`, `category`, or `sku` is preserved rather than
treated as a text-cleaning change.

### 5.2 Implemented Tag Cleaning

| Input or condition | Cleaned result |
|---|---|
| String tag or scalar string | Trim and normalize it to a one-item list. |
| Numeric scalar tag | Normalize it to a one-item list containing a string. |
| `None` tag value | Normalize to an empty list. |
| Unsupported scalar tag value | Normalize to an empty list. |
| String tag item | Trim surrounding whitespace. |
| Whitespace-only tag | Remove it. |
| Numeric tag item | Convert to a string. |
| Boolean or other unsupported tag item | Remove it. |
| Duplicate cleaned tag | Retain both occurrences and record a duplicate issue. |
| Missing `tags` field | Do not add the field. |

Tag cleaning preserves duplicate values and does not perform case folding.

### 5.3 Cleaning Scope Limitations

The current cleaner does **not** modify or standardize:

- numeric values;
- dimensions;
- stock or availability status;
- `meta.createdAt`, `meta.updatedAt`, or review dates;
- URLs;
- barcode values;
- nested review records;
- descriptions beyond trimming boundaries;
- category synonyms or category slug mappings; or
- missing fields other than `brand`.

### 5.4 Cleaning Issues

Each cleaning issue is a warning-style structure containing:

- `severity`;
- `field`;
- `action`;
- `message`;
- `original_value`;
- `cleaned_value`;
- optional `item_index`; and
- optional `duplicate_of_index`.

Collection-level cleaning adds `record_number` and `product_id` to each issue.
Cleaning issues are recorded as `WARNING` events and are not automatically
treated as post-cleaning data-quality failures.

---

## 6. Snapshot and Record Validation Rules

Validation is performed before cleaning.

### 6.1 Snapshot-Level Fatal Validation

Snapshot validation raises `ValueError` when:

- the JSON root is not a dictionary;
- `metadata` is not a dictionary;
- `products` is not a list;
- `source_url` is not a valid HTTPS URL;
- `collected_at_utc` is missing or is not a timezone-aware UTC timestamp;
- `record_count` is not a non-negative integer; or
- `record_count` does not equal `len(products)`.

Snapshot-level errors stop processing.

### 6.2 Record-Level Errors

A product is rejected when it:

- is not a dictionary;
- has an ID that is not a positive integer;
- has a duplicate positive integer ID within the snapshot;
- has a missing or blank title;
- has a missing or blank category; or
- has a price that is not a finite number or is negative.

The first record with a duplicated ID is accepted and the later duplicate is
rejected.

Rejected records are retained in the validation report under `rejected_records`.
They are not written to the accepted checkpoint or cleaned dataset.

### 6.3 Record-Level Warnings

The following conditions produce warnings but do not reject a record:

- leading or trailing whitespace in `title` or `category`;
- invalid or out-of-range optional numeric fields;
- invalid stock or minimum-order quantity;
- non-positive weight;
- unexpected brand or SKU value or whitespace in brand;
- unexpected text field types;
- unknown or missing availability status;
- stock/status inconsistency;
- invalid tags structure or tag content;
- invalid dimensions structure or values;
- invalid nested metadata structure or timestamps;
- invalid nested review structure or values;
- invalid image or thumbnail URLs.

For a valid duplicate ID check, duplicate status is an error, not a warning.

---

## 7. Data Quality Assessment

The function `assess_data_quality()` evaluates the reloaded cleaned dataset and
does not modify it.

### 7.1 Implemented Quality Checks

| Check ID | What it checks |
|---|---|
| `required_fields_completeness` | Missing or whitespace-only `id`, `title`, `category`, and `price`. |
| `expected_data_types` | Top-level and nested field types, including individual tag items. |
| `value_validity` | Numeric ranges, integer validity, dimensions, review ratings, and tag content. |
| `unique_product_ids` | Duplicate positive integer product IDs. |
| `stock_availability_consistency` | Stock/status missing values, allowed status values, and stock/status agreement. |
| `nested_integrity` | Required nested keys and values for dimensions, reviews, and metadata. |
| `lineage_integrity` | Dataset counts and `source_record_numbers` against raw and cleaned record counts. |

Each check result contains `check_id`, `dimension`, `status`, `checked_records`,
`failed_records`, and `message`. Status is `passed` or `failed`.

### 7.2 Required-Field Completeness

The required fields are exactly:

- `id`
- `title`
- `category`
- `price`

`None`, empty strings, and whitespace-only strings are missing. A missing optional
`brand` is not part of this completeness check.

### 7.3 Expected Data Types

Top-level checked types are:

| Field | Expected behavior |
|---|---|
| `id`, `stock`, `weight`, `minimumOrderQuantity` | Exact Python `int` type. |
| `title`, `category`, `availabilityStatus` | String. |
| `price`, `discountPercentage`, `rating` | Numeric, excluding booleans. |
| `brand` | `None` or string. |
| `tags` | List; each item must be a string. |
| `dimensions`, `meta` | Dictionary. |
| `reviews` | List. |

Nested checks verify dimension values, review field types, and metadata field
types. Missing nested values are not duplicate type errors.

### 7.4 Value Validity

Implemented numeric rules are:

| Field | Rule |
|---|---|
| `price` | Greater than or equal to 0. |
| `discountPercentage` | From 0 through 100. |
| `rating` | From 0 through 5. |
| `id` | Positive integer. |
| `stock` | Non-negative integer. |
| `weight` | Non-negative integer. |
| `minimumOrderQuantity` | Positive integer. |
| `dimensions.width`, `height`, `depth` | Finite number greater than 0. |
| `reviews[*].rating` | Finite number from 1 through 5. |
| `tags[*]` | String must not be empty or whitespace-only. |

Finite-number checks reject `NaN` and infinite values.

### 7.5 Product ID Uniqueness

Only positive integer IDs participate in the uniqueness check. Every record
whose valid positive integer ID appears more than once is marked as an issue.

The report metrics contain:

- `duplicate_product_ids`: number of duplicated ID values;
- `products_with_duplicate_ids`: number of records in duplicate ID groups.

### 7.6 Stock and Availability Consistency

The check:

- reports missing `stock`;
- reports missing `availabilityStatus`;
- allows only `In Stock`, `Low Stock`, and `Out of Stock`;
- requires `Out of Stock` to have stock equal to 0; and
- requires `In Stock` or `Low Stock` to have stock greater than 0.

### 7.7 Nested Integrity

The dimensions object must contain:

- `width`
- `height`
- `depth`

Each review object must contain:

- `rating`
- `comment`
- `date`
- `reviewerName`
- `reviewerEmail`

The review `date` must be a string containing a timezone-aware ISO 8601
datetime.

The metadata object must contain:

- `createdAt`
- `updatedAt`
- `barcode`
- `qrCode`

`createdAt` and `updatedAt` must be timezone-aware ISO 8601 datetimes.

### 7.8 Lineage Integrity

The lineage check validates:

- `raw_record_count`;
- `accepted_record_count`;
- `cleaned_record_count`;
- the consistency of accepted and cleaned counts with the product array;
- the accepted count not exceeding the raw count;
- `source_record_numbers` as a list;
- one positive integer source record number per cleaned product;
- no duplicate source record numbers; and
- source record numbers not exceeding the raw record count.

Dataset-level lineage issues affect the dataset-level record count. Record-level
lineage issues include the product and source record number when available.

### 7.9 Quality Metrics and Summary

The data-quality section contains:

```json
{
  "summary": {},
  "metrics": {},
  "checks": [],
  "issues": []
}
```

Summary fields are:

- `total_products`
- `total_checks`
- `passed_checks`
- `failed_checks`
- `total_issues`
- `issues_by_severity`

Metrics are:

- `missing_values`
- `duplicate_product_ids`
- `products_with_duplicate_ids`
- `invalid_values`
- `products_with_quality_issues`

Every data-quality issue has `severity: "error"` and is tagged with a check ID,
dimension, record number, product ID, field, and message.

### 7.10 Validation, Cleaning, and Data Quality Issues

The three issue types have different meanings:

| Issue type | Origin | Effect |
|---|---|---|
| Validation issue | Pre-cleaning `validate_snapshot()` | Errors reject a record; warnings allow it into the accepted checkpoint. |
| Cleaning issue | `clean_products()` | Documents a cleaning action or detected tag/property condition. It is not an automatic quality failure. |
| Data quality issue | `assess_data_quality()` | Reports a post-cleaning quality failure and has severity `error`. |

Cleaning issue counts do not determine `data_quality.summary.failed_checks`.
For example, normalization of 92 missing brands is a cleaning activity but is not
a data-quality failure after the cleaned value is represented as `None`.

---

## 8. Export Schema

The CSV exporter does not create derived analytical fields. It exposes cleaned
source values and selected flattened nested values.

### 8.1 Products CSV

Filename pattern:

```text
data/exports/products_YYYYMMDDTHHMMSS_ffffffZ.csv
```

Exact columns in order:

| Column | Source/derived representation |
|---|---|
| `id` | `product.id` |
| `title` | `product.title` |
| `description` | `product.description` |
| `category` | `product.category` |
| `price` | `product.price` |
| `discount_percentage` | `product.discountPercentage` |
| `rating` | `product.rating` |
| `stock` | `product.stock` |
| `tags` | `product.tags` serialized as a JSON string |
| `brand` | `product.brand` |
| `sku` | `product.sku` |
| `weight` | `product.weight` |
| `dimension_width` | `product.dimensions.width` |
| `dimension_height` | `product.dimensions.height` |
| `dimension_depth` | `product.dimensions.depth` |
| `warranty_information` | `product.warrantyInformation` |
| `shipping_information` | `product.shippingInformation` |
| `availability_status` | `product.availabilityStatus` |
| `return_policy` | `product.returnPolicy` |
| `minimum_order_quantity` | `product.minimumOrderQuantity` |
| `barcode` | `product.meta.barcode` |
| `created_at` | `product.meta.createdAt` |
| `updated_at` | `product.meta.updatedAt` |
| `qr_code` | `product.meta.qrCode` |
| `images` | `product.images` serialized as a JSON string |
| `thumbnail` | `product.thumbnail` |

`tags` and `images` use `json.dumps(..., ensure_ascii=False)`. If the source
value is `None`, the CSV field is an empty cell. The JSON strings preserve
Unicode.

CSV numeric values and strings are rendered by Python's `csv` module. No currency
conversion or additional rounding is performed. Barcode values are taken from
the cleaned metadata as strings, although spreadsheet applications may interpret
long numeric-looking cells automatically.

### 8.2 Reviews CSV

Filename pattern:

```text
data/exports/reviews_YYYYMMDDTHHMMSS_ffffffZ.csv
```

Exact columns in order:

| Column | Source/derived representation |
|---|---|
| `product_id` | Product `id` for the parent product |
| `review_index` | One-based position of the review in the product's `reviews` array |
| `rating` | `review.rating` |
| `comment` | `review.comment` |
| `date` | `review.date` |
| `reviewer_name` | `review.reviewerName` |
| `reviewer_email` | `review.reviewerEmail` |

The reviews export produces one row per review. The relationship to the product
dataset is `reviews.product_id = products.id`. The exporter enumerates reviews
starting from 1 and includes `reviewerEmail` unchanged.

---

## 9. Observed Dataset Profile

The following figures were verified against an available snapshot collected on
December 14, 2026:

| Metric | Observed value |
|---|---:|
| Product records | 194 |
| Unique product IDs | 194 |
| Distinct categories | 24 |
| Products with a brand value | 102 |
| Products with a missing brand value | 92 |
| Review records | 582 |
| Reviews per product | 3 |
| Unique product titles | 193 |

The observed snapshot matched the December 14, 2026 raw artifact in
`data/raw/`, including 194 products and 582 reviews. These are snapshot
observations, not permanent DummyJSON constraints.

The observed quality report for that snapshot showed:

- 194 products;
- 7 checks;
- 7 checks passed;
- 0 data-quality issues;
- 92 cleaning actions for missing brands; and
- 0 validation errors or warnings.

The 92 missing-brand cleaning actions are not quality failures because the
cleaned implementation represents missing optional brands consistently as
`None`.

---

## 10. Known Limitations and Data Handling Notes

- DummyJSON is mock data and must not be presented as real Egyptian market
  intelligence.
- Price currency is not established.
- Weight and dimension units are not established.
- Missing brand values are allowed and normalized to `None`.
- Duplicate titles do not imply duplicate products.
- IDs are source-specific identifiers.
- The cleaner preserves title, brand, and SKU capitalization rather than
  imposing a global case convention.
- The cleaner does not standardize timestamps, URLs, dimensions, numeric fields,
  or category aliases.
- Cleaning issues are audit records, not automatic quality failures.
- A validation warning does not reject a record; a validation error does.
- The quality assessment is based on the cleaned dataset after the cleaner and
  data loader have been applied.
- The review and product CSV exports contain mock reviewer names and email-like
  values. The review export should not be published publicly without a privacy
  and purpose review.
- Barcode values are kept as source text; fixed barcode length or checksum rules
  are not implemented.

---

## 11. Planned Enhancements

The following items are not implemented and are not described as current pipeline
behavior:

- converting or standardizing cleaned timestamps;
- cleaning dimensions or numeric fields beyond source-type and validation logic;
- category synonym mappings or category hierarchy normalization;
- deriving analytical fields such as discount amount or average review rating;
- assigning price currency or EGP conversion;
- assigning weight or dimension units;
- SQLite storage;
- removing duplicate tags, because the current implementation intentionally
  retains duplicate tags and reports them.

Any future implementation should update this dictionary and retain the raw
snapshot as the source of truth.

---

## 12. Change History

| Date | Change |
|---|---|
| 2026-12-01 | Initial Data Dictionary created for the raw DummyJSON snapshot structure. |
| 2026-12-15 | Updated to describe the implemented validation, cleaning, accepted checkpoint, cleaned dataset, unified quality report, and CSV export pipeline. |
