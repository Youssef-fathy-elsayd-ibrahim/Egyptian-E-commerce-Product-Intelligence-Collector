import logging
import math
from datetime import datetime
from typing import Any





REQUIRED_FIELDS = (
    "id",
    "title",
    "category",
    "price"
)



# Helper functions.
def _is_missing(value: Any) -> bool:
    """
    Determine whether a field contains a missing value.

    None and whitespace-only strings are considered missing.
    """
    if value is None:
       return True
    if isinstance(value, str) and not value.strip(): 
        return True

    return False

def _has_expected_type(field: str, value: Any) -> bool:
    """
    Check whether a field value has its expected Python data type.
    """

    if field in ("id", "stock", "weight", "minimumOrderQuantity"):
        return type(value) is int

    if field in ("title", "category", "availabilityStatus"):
        return isinstance(value, str)

    if field in ("price", "discountPercentage", "rating"):
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
        )

    if field == "brand":
        return value is None or isinstance(value, str)

    if field == "tags":
        return isinstance(value, list)

    if field in ("dimensions", "meta"):
        return isinstance(value, dict)

    if field == "reviews":
        return isinstance(value, list)

    return True



def _get_nested_type_issues(product: dict) -> list[tuple[str, str]]:
    """
    Return data type issues found inside nested product fields.

    Missing nested keys and empty values are handled separately
    by nested integrity and completeness checks.
    """

    nested_issues = []

    # -----------------------------------------
    # Dimensions
    # -----------------------------------------
    
    dimensions = product.get("dimensions")

    if isinstance(dimensions, dict):
        for field in ("width", "height", "depth"):
            if field not in dimensions:
                continue

            value = dimensions[field]

            if _is_missing(value):
                continue

            is_numeric = (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
            )

            if not is_numeric:
                nested_issues.append((f"dimensions.{field}", "Dimension value must be numeric."))


    # -----------------------------------------
    # Reviews
    # -----------------------------------------

    reviews = product.get("reviews")

    if isinstance(reviews, list):

        for review_index, review in enumerate(reviews):

            review_path = f"reviews[{review_index}]"

            if not isinstance(review, dict):
                nested_issues.append((
                    review_path,
                    "Each review must be a dictionary."
                ))
                continue

            expected_review_types = {
                "rating": "numeric",
                "comment": "string",
                "date": "string",
                "reviewerName": "string",
                "reviewerEmail": "string"
            }

            for field, expected_type in expected_review_types.items():

                if field not in review:
                    continue

                value = review[field]

                if _is_missing(value):
                    continue

                if expected_type == "numeric":
                    valid_type = (
                        isinstance(value, (int, float))
                        and not isinstance(value, bool)
                    )
                else:
                    valid_type = isinstance(value, str)

                if not valid_type:
                    nested_issues.append((
                        f"{review_path}.{field}",
                        f"Review field must have type {expected_type}."
                    ))

    # -----------------------------------------
    # Metadata
    # -----------------------------------------

    meta = product.get("meta")

    if isinstance(meta, dict):

        expected_meta_fields = (
            "barcode",
            "createdAt",
            "updatedAt",
            "qrCode"
        )

        for field in expected_meta_fields:

            if field not in meta:
                continue

            value = meta[field]

            if _is_missing(value):
                continue

            if not isinstance(value, str):
                nested_issues.append((
                    f"meta.{field}",
                    "Metadata field must be a string."
                ))

    return nested_issues





def _get_value_validity_issues(product: dict) -> list[tuple[str, str]]:
    """
    Return value validity issues found in top-level and nested fields.

    Fields with missing values or unexpected data types are skipped.
    Their issues are handled by completeness and data type checks.
    """

    validity_issues = []

    # -----------------------------------------
    # Top-level numeric fields
    # -----------------------------------------

    numeric_rules = {
        "price": {
            "minimum": 0,
            "maximum": None,
            "message": "Price must be greater than or equal to 0."
        },
        "discountPercentage": {
            "minimum": 0,
            "maximum": 100,
            "message": "Discount percentage must be between 0 and 100."
        },
        "rating": {
            "minimum": 0,
            "maximum": 5,
            "message": "Product rating must be between 0 and 5."
        }
    }

    for field, rule in numeric_rules.items():

        if field not in product:
            continue

        value = product[field]

        if _is_missing(value):
            continue

        # Wrong types are handled by the data type check.
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
        ):
            continue

        if not math.isfinite(value):
            validity_issues.append((
                field,
                f"Field '{field}' must contain a finite number."
            ))
            continue

        if value < rule["minimum"]:
            validity_issues.append((
                field,
                rule["message"]
            ))
            continue

        if (
            rule["maximum"] is not None
            and value > rule["maximum"]
        ):
            validity_issues.append((
                field,
                rule["message"]
            ))

    # -----------------------------------------
    # Top-level integer fields
    # -----------------------------------------

    integer_rules = {
        "id": {
            "minimum": 1,
            "message": "Product ID must be a positive integer."
        },
        "stock": {
            "minimum": 0,
            "message": "Stock must be a non-negative integer."
        },
        "weight": {
            "minimum": 0,
            "message": "Weight must be a non-negative integer."
        },
        "minimumOrderQuantity": {
            "minimum": 1,
            "message": "Minimum order quantity must be a positive integer."
        }
    }

    for field, rule in integer_rules.items():

        if field not in product:
            continue

        value = product[field]

        if _is_missing(value):
            continue

        # Wrong types are handled by the data type check.
        if type(value) is not int:
            continue

        if value < rule["minimum"]:
            validity_issues.append((
                field,
                rule["message"]
            ))

    # -----------------------------------------
    # Nested dimensions
    # -----------------------------------------

    dimensions = product.get("dimensions")

    if isinstance(dimensions, dict):

        for field in ("width", "height", "depth"):

            if field not in dimensions:
                continue

            value = dimensions[field]

            if _is_missing(value):
                continue

            # Wrong types are handled by the nested data type check.
            if (
                not isinstance(value, (int, float))
                or isinstance(value, bool)
            ):
                continue

            field_path = f"dimensions.{field}"

            if not math.isfinite(value):
                validity_issues.append((
                    field_path,
                    "Dimension value must be a finite number."
                ))
                continue

            if value <= 0:
                validity_issues.append((
                    field_path,
                    "Dimension value must be greater than 0."
                ))

    # -----------------------------------------
    # Nested review ratings
    # -----------------------------------------

    reviews = product.get("reviews")

    if isinstance(reviews, list):

        for review_index, review in enumerate(reviews):

            if not isinstance(review, dict):
                continue

            if "rating" not in review:
                continue

            value = review["rating"]

            if _is_missing(value):
                continue

            # Wrong types are handled by the nested data type check.
            if (
                not isinstance(value, (int, float))
                or isinstance(value, bool)
            ):
                continue

            field_path = f"reviews[{review_index}].rating"

            if not math.isfinite(value):
                validity_issues.append((
                    field_path,
                    "Review rating must be a finite number."
                ))
                continue

            if not 1 <= value <= 5:
                validity_issues.append((
                    field_path,
                    "Review rating must be between 1 and 5."
                ))


    # -----------------------------------------
    # Tags content validity
    # -----------------------------------------

    tags = product.get("tags")

    if isinstance(tags, list):

        for tag_index, tag in enumerate(tags):

            # Wrong types are handled by the data type check.
            if not isinstance(tag, str):
                continue

            if not tag.strip():
                validity_issues.append((
                    f"tags[{tag_index}]",
                    "Tag must not be empty or whitespace-only."
                ))

    return validity_issues



def _get_duplicate_product_id_groups(products: list[dict]) -> dict[int, list[int]]:
    """
    Identify groups of product records that share the same valid product ID.

    Only positive integers are considered valid IDs.
    The dictionary maps each duplicated product ID to the
    dataset indexes of all records containing that ID.
    """

    id_occurrences = {}

    for record_index, product in enumerate(products):
        product_id = product.get("id")

        # Only valid positive integer IDs participate in uniqueness checks.
        if type(product_id) is not int or product_id <= 0:
            continue

        id_occurrences.setdefault(product_id, []).append(record_index)

    duplicate_id_groups = {
        product_id: record_index 
        for product_id, record_index in id_occurrences.items()
        if len(record_index) > 1
        }

    return duplicate_id_groups










def _is_valid_iso_datetime(value: str) -> bool:
    """
    Check whether a string contains a valid ISO 8601
    datetime with timezone information.
    """
    if not isinstance(value, str) or not value.strip():
        return False

    try:
        parsed_datetime = datetime.fromisoformat(
            value.strip().replace("Z", "+00:00")
        )
    except ValueError:
        return False

    return parsed_datetime.tzinfo is not None


def _get_consistency_issues(
    product: dict
) -> list[tuple[str, str]]:
    """
    Check logical consistency between stock and availability status.

    Missing stock and availability values are reported here.
    Unexpected data types are handled by the data type check.
    """
    issues = []

    stock = product.get("stock")
    status = product.get("availabilityStatus")

    if _is_missing(stock):
        issues.append((
            "stock",
            "Stock value is missing."
        ))

    if _is_missing(status):
        issues.append((
            "availabilityStatus",
            "Availability status is missing."
        ))

    if issues:
        return issues

    if type(stock) is not int or not isinstance(status, str):
        return issues

    expected_statuses = {
        "In Stock",
        "Low Stock",
        "Out of Stock"
    }

    if status not in expected_statuses:
        issues.append((
            "availabilityStatus",
            f"Unknown availability status: '{status}'."
        ))
        return issues

    if status == "Out of Stock" and stock != 0:
        issues.append((
            "availabilityStatus",
            "Out of Stock products must have stock equal to 0."
        ))

    elif status in ("In Stock", "Low Stock") and stock <= 0:
        issues.append((
            "availabilityStatus",
            f"{status} products must have stock greater than 0."
        ))

    return issues


def _get_nested_integrity_issues(
    product: dict
) -> list[tuple[str, str]]:
    """
    Check the structural integrity and required content
    of nested product fields.

    Data types and numeric value validity are handled
    by their dedicated checks.
    """
    issues = []

    # -----------------------------------------
    # Dimensions
    # -----------------------------------------

    dimensions = product.get("dimensions")

    if not isinstance(dimensions, dict):
        if "dimensions" not in product or _is_missing(dimensions):
            issues.append((
                "dimensions",
                "Dimensions object is missing."
            ))

    else:
        for field in ("width", "height", "depth"):
            field_path = f"dimensions.{field}"

            if field not in dimensions:
                issues.append((
                    field_path,
                    f"Required dimension field '{field}' is missing."
                ))
                continue

            value = dimensions[field]

            if _is_missing(value):
                issues.append((
                    field_path,
                    f"Required dimension field '{field}' is empty."
                ))

    # -----------------------------------------
    # Reviews
    # -----------------------------------------

    reviews = product.get("reviews")

    if not isinstance(reviews, list):
        if "reviews" not in product or _is_missing(reviews):
            issues.append((
                "reviews",
                "Reviews collection is missing."
            ))

    else:
        required_review_fields = (
            "rating",
            "comment",
            "date",
            "reviewerName",
            "reviewerEmail"
        )

        required_text_fields = (
            "comment",
            "date",
            "reviewerName",
            "reviewerEmail"
        )

        for review_index, review in enumerate(reviews):
            if not isinstance(review, dict):
                continue

            review_path = f"reviews[{review_index}]"

            for field in required_review_fields:
                field_path = f"{review_path}.{field}"

                if field not in review:
                    issues.append((
                        field_path,
                        f"Required review field '{field}' is missing."
                    ))
                    continue

                value = review[field]

                if _is_missing(value):
                    issues.append((
                        field_path,
                        f"Required review field '{field}' is empty."
                    ))
                    continue

                if (
                    field in required_text_fields
                    and not isinstance(value, str)
                ):
                    continue

                if (
                    field == "date"
                    and isinstance(value, str)
                    and not _is_valid_iso_datetime(value)
                ):
                    issues.append((
                        field_path,
                        "Review date must be a valid ISO 8601 datetime."
                    ))

    # -----------------------------------------
    # Metadata
    # -----------------------------------------

    meta = product.get("meta")

    if not isinstance(meta, dict):
        if "meta" not in product or _is_missing(meta):
            issues.append((
                "meta",
                "Product metadata object is missing."
            ))

    else:
        required_meta_fields = (
            "createdAt",
            "updatedAt",
            "barcode",
            "qrCode"
        )

        timestamp_fields = (
            "createdAt",
            "updatedAt"
        )

        for field in required_meta_fields:
            field_path = f"meta.{field}"

            if field not in meta:
                issues.append((
                    field_path,
                    f"Required metadata field '{field}' is missing."
                ))
                continue

            value = meta[field]

            if _is_missing(value):
                issues.append((
                    field_path,
                    f"Required metadata field '{field}' is empty."
                ))
                continue

            if not isinstance(value, str):
                continue

            if (
                field in timestamp_fields
                and not _is_valid_iso_datetime(value)
            ):
                issues.append((
                    field_path,
                    f"Metadata field '{field}' must be a valid ISO 8601 datetime."
                ))

    return issues


def _get_lineage_integrity_issues(
    metadata: dict,
    products: list[dict]
) -> list[tuple[int | None, str, str]]:
    """
    Validate dataset metadata and source record lineage.

    Each issue contains:
    (record_index, field_path, message)

    record_index is None for dataset-level metadata issues.
    """
    issues = []

    if not isinstance(metadata, dict):
        return [(
            None,
            "metadata",
            "Dataset metadata must be a dictionary."
        )]

    count_fields = (
        "raw_record_count",
        "accepted_record_count",
        "cleaned_record_count"
    )

    valid_counts = {}

    for field in count_fields:
        value = metadata.get(field)

        if type(value) is not int or value < 0:
            issues.append((
                None,
                field,
                f"'{field}' must be a non-negative integer."
            ))
        else:
            valid_counts[field] = value

    if (
        "accepted_record_count" in valid_counts
        and valid_counts["accepted_record_count"] != len(products)
    ):
        issues.append((
            None,
            "accepted_record_count",
            "Accepted record count must match the number of products."
        ))

    if (
        "cleaned_record_count" in valid_counts
        and valid_counts["cleaned_record_count"] != len(products)
    ):
        issues.append((
            None,
            "cleaned_record_count",
            "Cleaned record count must match the number of products."
        ))

    if (
        "raw_record_count" in valid_counts
        and "accepted_record_count" in valid_counts
        and valid_counts["accepted_record_count"] > valid_counts["raw_record_count"]
    ):
        issues.append((
            None,
            "accepted_record_count",
            "Accepted record count cannot exceed raw record count."
        ))

    source_numbers = metadata.get("source_record_numbers")

    if not isinstance(source_numbers, list):
        issues.append((
            None,
            "source_record_numbers",
            "Source record numbers must be a list."
        ))
        return issues

    if len(source_numbers) != len(products):
        issues.append((
            None,
            "source_record_numbers",
            "Source record numbers count must match the number of products."
        ))

    seen_numbers = set()

    raw_count = valid_counts.get("raw_record_count")

    for record_index, record_number in enumerate(source_numbers):

        field_path = f"source_record_numbers[{record_index}]"

        if type(record_number) is not int or record_number <= 0:
            issues.append((
                record_index,
                field_path,
                "Source record number must be a positive integer."
            ))
            continue

        if record_number in seen_numbers:
            issues.append((
                record_index,
                field_path,
                f"Source record number '{record_number}' is duplicated."
            ))
        else:
            seen_numbers.add(record_number)

        if raw_count is not None and record_number > raw_count:
            issues.append((
                record_index,
                field_path,
                "Source record number cannot exceed raw record count."
            ))

    return issues













def assess_data_quality(
        cleaned_dataset: dict,
        logger: logging.Logger
) -> dict:
    """
    Assess the quality of a cleaned product dataset.

    Current checks:
    - Required-field completeness.
    - Expected data types.
    - Value validity.
    - Product ID uniqueness.
    - Stock and availability consistency.
    - Nested data integrity.
    - Dataset lineage integrity.

    The dataset is read-only and must not be modified.
    """

    metadata = cleaned_dataset.get("metadata", {})
    products = cleaned_dataset.get("products", [])


    total_products = len(products)


    missing_values = {}
    issues = []

    completeness_failed_records = set()
    type_failed_records = set()
    validity_failed_records = set()
    uniqueness_failed_records = set()
    consistency_failed_records = set()
    nested_integrity_failed_records = set()
    lineage_failed_records = set()
    invalid_values = {}

    source_record_numbers = (
        metadata.get("source_record_numbers", [])
        if isinstance(metadata, dict)
        else []
    )

    for record_index, product in enumerate(products):
        

        source_record_number = None

        if (
            isinstance(source_record_numbers, list)
            and record_index < len(source_record_numbers)
            and type(source_record_numbers[record_index]) is int
            and source_record_numbers[record_index] > 0
        ):
            source_record_number = source_record_numbers[record_index]
        product_id = product.get("id")


        # -----------------------------------------
        # 1. Missing-value metrics
        # -----------------------------------------

        for field, value in product.items():
            if _is_missing(product[field]):
                missing_values[field] = (missing_values.get(field, 0) + 1)


        

        # count required fields that are completely absent.
        for field in REQUIRED_FIELDS:
            if field not in product:
                missing_values[field] = (missing_values.get(field, 0) + 1)

        # -----------------------------------------
        # 2. Completeness check
        # -----------------------------------------

        for field in REQUIRED_FIELDS:
            if _is_missing(product.get(field)):
                completeness_failed_records.add(record_index)


                issues.append({
                    "severity": "error",
                    "check_id": "required_fields_completeness",
                    "dimension": "completeness",
                    "record_number": source_record_number,
                    "product_id": product_id,
                    "field": field,
                    "message": (f"Required field '{field}' is missing or contains a blank value.")
                })


        # -----------------------------------------
        # 3. Expected data types check
        # -----------------------------------------

        field_to_validate = (
            "id",
            "title",
            "category",
            "price",
            "discountPercentage",
            "rating",
            "stock",
            "weight",
            "minimumOrderQuantity",
            "brand",
            "tags",
            "dimensions",
            "reviews",
            "meta",
            "availabilityStatus"
        )

        for field in field_to_validate:
            # Missing required fields are handled by completeness.
            # Missing optional values are not type errors.
            if field not in product:
                continue

            value = product[field]

            if _is_missing(value):
                continue

            if not _has_expected_type(field, value):

                type_failed_records.add(record_index)

                issues.append({
                    "severity": "error",
                    "check_id": "expected_data_types",
                    "dimension": "data_types",
                    "record_number": source_record_number,
                    "product_id": product_id,
                    "field": field,
                    "message": (
                        f"Field '{field}' has an unexpected "
                        f"data type: {type(value).__name__}."
                    )
                })

                continue

            # Validate individual tag items.
            if field == "tags":

                for tag_index, tag in enumerate(value):

                    if not isinstance(tag, str):

                        type_failed_records.add(record_index)

                        issues.append({
                            "severity": "error",
                            "check_id": "expected_data_types",
                            "dimension": "data_types",
                            "record_number": source_record_number,
                            "product_id": product_id,
                            "field": f"tags[{tag_index}]",
                            "message": (
                                "Each tag must be a string. "
                                f"Found: {type(tag).__name__}."
                            )
                        })

        # -----------------------------------------
        # 4. Nested data types check
        # -----------------------------------------
        nested_type_issues = _get_nested_type_issues(product)
        for field_path, message in nested_type_issues:
        
            type_failed_records.add(record_index)
            issues.append({
                "severity": "error",
                "check_id": "expected_data_types",
                "dimension": "data_types",
                "record_number": source_record_number,
                "product_id": product_id,
                "field": field_path,
                "message": message
            })




        # -----------------------------------------
        # 5. Value validity check
        # -----------------------------------------

        value_validity_issues = _get_value_validity_issues(product)

        for field_path, message in value_validity_issues:

            validity_failed_records.add(record_index)

            invalid_values[field_path] = (
                invalid_values.get(field_path, 0) + 1
            )

            issues.append({
                "severity": "error",
                "check_id": "value_validity",
                "dimension": "validity",
                "record_number": source_record_number,
                "product_id": product_id,
                "field": field_path,
                "message": message
            })



        
        # -----------------------------------------
        # 6. Consistency check
        # -----------------------------------------

        consistency_issues = _get_consistency_issues(product)

        for field_path, message in consistency_issues:

            consistency_failed_records.add(record_index)

            issues.append({
                "severity": "error",
                "check_id": "stock_availability_consistency",
                "dimension": "consistency",
                "record_number": source_record_number,
                "product_id": product_id,
                "field": field_path,
                "message": message
            })

        # -----------------------------------------
        # 7. Nested integrity check
        # -----------------------------------------

        nested_integrity_issues = (
            _get_nested_integrity_issues(product)
        )

        for field_path, message in nested_integrity_issues:

            nested_integrity_failed_records.add(record_index)

            issues.append({
                "severity": "error",
                "check_id": "nested_integrity",
                "dimension": "nested_integrity",
                "record_number": source_record_number,
                "product_id": product_id,
                "field": field_path,
                "message": message
            })


    # -----------------------------------------
    # 8. Uniqueness check
    # -----------------------------------------

    duplicate_id_groups = _get_duplicate_product_id_groups(products)

    for record_index, product in enumerate(products):
        product_id = product.get("id")

        # Skip records whose IDs are invalid or not duplicated.
        if(type(product_id) is not int or product_id not in duplicate_id_groups):
            continue

        source_record_number = None
        if (
            isinstance(source_record_numbers, list)
            and record_index < len(source_record_numbers)
            and type(source_record_numbers[record_index]) is int
            and source_record_numbers[record_index] > 0
        ):
            source_record_number = source_record_numbers[record_index]
        
        uniqueness_failed_records.add(record_index)


        issues.append({
        "severity": "error",
        "check_id": "unique_product_ids",
        "dimension": "uniqueness",
        "record_number": source_record_number,
        "product_id": product_id,
        "field": "id",
        "message": (f"Product ID '{product_id}' appears in multiple product records.")
        })




    # -----------------------------------------
    # 9. Lineage integrity check
    # -----------------------------------------

    lineage_issues = _get_lineage_integrity_issues(
        metadata,
        products
    )

    for record_index, field_path, message in lineage_issues:

        if record_index is None:
            # Dataset-level lineage problems affect the dataset.
            lineage_failed_records.update(range(total_products))

            source_record_number = None
            product_id = None

        else:
            

            source_record_number = None
            product_id = None

            if record_index < total_products:
                lineage_failed_records.add(record_index)
                product_id = products[record_index].get("id")

                if (
                    isinstance(source_record_numbers, list)
                    and record_index < len(source_record_numbers)
                    and type(source_record_numbers[record_index]) is int
                    and source_record_numbers[record_index] > 0
                ):
                    source_record_number = source_record_numbers[record_index]

        issues.append({
            "severity": "error",
            "check_id": "lineage_integrity",
            "dimension": "lineage_integrity",
            "record_number": source_record_number,
            "product_id": product_id,
            "field": field_path,
            "message": message
        })

    




    # -----------------------------------------
    # 10. Build check results
    # -----------------------------------------

    completeness_failed_count = len(completeness_failed_records)
    type_failed_count = len(type_failed_records)
    validity_failed_count = len(validity_failed_records)
    uniqueness_failed_count = len(uniqueness_failed_records)
    consistency_failed_count = len(consistency_failed_records)
    nested_integrity_failed_count = len(nested_integrity_failed_records)
    lineage_failed_count = len(lineage_failed_records)

    completeness_status = ("failed" if completeness_failed_count > 0 else "passed")
    type_status = ("failed" if type_failed_count > 0 else "passed")
    validity_status = ("failed" if validity_failed_count > 0 else "passed")
    uniqueness_status = ("failed" if uniqueness_failed_count > 0 else "passed")
    consistency_status = ("failed" if consistency_failed_count > 0 else "passed")
    nested_integrity_status = ("failed" if nested_integrity_failed_count > 0 else "passed")
    lineage_status = ("failed" if lineage_failed_count > 0 
                      or any(issue["check_id"] == "lineage_integrity" for issue in issues) 
                      else "passed")


    checks = [
        {
            "check_id": "required_fields_completeness",
            "dimension": "completeness",
            "status": completeness_status,
            "checked_records": total_products,
            "failed_records": completeness_failed_count,
            "message": (
                "All required fields are present."
                if completeness_status == "passed"
                else (f"{completeness_failed_count} product record(s) have missing required fields.")
            )
        },
        {
            "check_id": "expected_data_types",
            "dimension": "data_types",
            "status": type_status,
            "checked_records": total_products,
            "failed_records": type_failed_count,
            "message": (
                "All checked fields have expected data types."
                if type_status == "passed"
                else (f"{type_failed_count} product record(s) contain unexpected data types.")
            )
        },
        {
            "check_id": "value_validity",
            "dimension": "validity",
            "status": validity_status,
            "checked_records": total_products,
            "failed_records": validity_failed_count,
            "message": (
                "All checked values satisfy their validity rules."
                if validity_status == "passed"
                else (
                    f"{validity_failed_count} product record(s) "
                    "contain invalid values."
                )
            )
        },
        {
            "check_id": "unique_product_ids",
            "dimension": "uniqueness",
            "status": uniqueness_status,
            "checked_records": total_products,
            "failed_records": uniqueness_failed_count,
            "message": (
                "All valid product IDs are unique."
                if uniqueness_status == "passed"
                else (
                    f"{uniqueness_failed_count} product record(s) "
                    "belong to duplicate product ID groups."
                )
            )
        },
        {
            "check_id": "stock_availability_consistency",
            "dimension": "consistency",
            "status": consistency_status,
            "checked_records": total_products,
            "failed_records": consistency_failed_count,
            "message": (
                "Stock and availability statuses are consistent."
                if consistency_status == "passed"
                else (
                    f"{consistency_failed_count} product record(s) "
                    "have inconsistent stock and availability statuses."
                )
            )
        },
        {
            "check_id": "nested_integrity",
            "dimension": "nested_integrity",
            "status": (
                "failed"
                if nested_integrity_failed_count > 0
                else "passed"
            ),
            "checked_records": total_products,
            "failed_records": nested_integrity_failed_count,
            "message": (
                "All nested product structures are complete and valid."
                if nested_integrity_failed_count == 0
                else (
                    f"{nested_integrity_failed_count} product record(s) "
                    "have nested integrity issues."
                )
            )
        },
        {
            "check_id": "lineage_integrity",
            "dimension": "lineage_integrity",
            "status": lineage_status,
            "checked_records": total_products,
            "failed_records": lineage_failed_count,
            "message": (
                "Dataset lineage metadata is consistent."
                if lineage_status == "passed"
                else (
                    f"{lineage_failed_count} product record(s) "
                    "are affected by lineage integrity issues."
                )
            )
        }

    ]

    # A product with issues in both checks is counted once.
    products_with_quality_issues = (
                                    completeness_failed_records
                                    | type_failed_records
                                    | validity_failed_records
                                    | uniqueness_failed_records
                                    | consistency_failed_records
                                    | nested_integrity_failed_records
                                    | lineage_failed_records
                                )

    total_issues = len(issues)

    passed_checks = sum(check["status"] == "passed" for check in checks)
    failed_checks = sum(check["status"] == "failed" for check in checks)


    report = {
        "summary": {
            "total_products": total_products,
            "total_checks": len(checks),
            "passed_checks": passed_checks,
            "failed_checks": failed_checks,
            "total_issues": total_issues,
            "issues_by_severity": {
                "error": total_issues,
                "warning": 0
            }
        },
        "metrics": {
            "missing_values": missing_values,
            "duplicate_product_ids": len(duplicate_id_groups),
            "products_with_duplicate_ids": uniqueness_failed_count,
            "invalid_values": invalid_values,
            "products_with_quality_issues": len(
                products_with_quality_issues
            )
        },
        "checks": checks,
        "issues": issues
    }

    logger.info(
        "Data quality assessment completed | "
        "Products: %s | Checks: %s | Issues: %s",
        total_products,
        len(checks),
        total_issues
    )

    return report





        
