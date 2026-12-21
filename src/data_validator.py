import logging
import math
from datetime import datetime, timedelta
from typing import Any
from urllib.parse import urlparse



# --------------------------------------------------
# 1. Validation Helpers
# --------------------------------------------------

def is_valid_number(value: Any) -> bool:
    # Check whether a value is a finite intger or float.
    return(type(value) in (int, float) and math.isfinite(value))

def parse_utc_timestamp(value: Any) -> datetime | None:
    """
    Parse a timezone-aware UTC ISO 8601 timestamp.

    Returns None if the value is missing, invalid,
    or does not represent UTC.
    """

    if not isinstance(value, str):
        return None

    try:
        normalized_value = value

        if value.endswith("Z"):
            normalized_value = value[:-1] + "+00:00"

        parsed_datetime = datetime.fromisoformat(normalized_value)


        if parsed_datetime.tzinfo is None:
            return None

        if parsed_datetime.utcoffset() != timedelta(0):
            return None

        return parsed_datetime

    except (ValueError, OverflowError):
        return None


def is_valid_https_url(value: Any) -> bool:
    # Check whether a value is a valid HTTPS URL.

    if not isinstance(value, str) or not value.strip():
        return False

    try:
        parsed_url = urlparse(value)

        return(parsed_url.scheme == "https" and bool(parsed_url.netloc) and bool(parsed_url.hostname))

    except ValueError:
        return False


def create_issue(
        record_number: int | None,
        product_id: Any,
        field: str,
        severity: str,
        message: str
) -> dict:
    # Create a standardized validation issue.

    return{
        "record_number": record_number,
        "product_id": product_id,
        "field": field,
        "severity": severity,
        "message": message
    }


# --------------------------------------------------
# 2. Snapshot-Level Validation
# --------------------------------------------------

def validate_snapshot_structure(
        snapshot: Any,
        logger: logging.Logger
) -> tuple[dict, list]:
    """
    Validate the overall snapshot structure and metadata.

    Raises ValueError if the snapshot cannot be safely
    processed.
    """

    if not isinstance(snapshot, dict):
        raise ValueError("Invalid snapshot: root must be a dictionary.")

    metadata = snapshot.get("metadata")
    if not isinstance(metadata, dict):
        raise ValueError("Invalid snapshot: metadata must be a dictionary.")

    products = snapshot.get("products")
    if not isinstance(products, list):
            raise ValueError("Invalid snapshot: products must be a list.")

    # Validating source URL
    source_url = metadata.get("source_url")
    if not is_valid_https_url(source_url):
        raise ValueError("Invalid snapshot metadata: source_url must be a valid HTTPS URL")

    # Validating collection timestamp
    collected_at = metadata.get("collected_at_utc")
    if parse_utc_timestamp(collected_at) is None:
        raise ValueError(
            "Invalid snapshot metadata: collected_at_utc "
            "must be a valid UTC ISO 8601 timestamp."
        )

    # Validate reported record count
    record_count = metadata.get("record_count")
    if type(record_count) is not int or record_count < 0:
        raise ValueError(
            "Invalid snapshot metadata: record_count "
            "must be a non-negative integer."
        )

    if record_count != len(products):
        raise ValueError(
            f"Snapshot record count mismatch: "
            f"metadata reports {record_count}, "
            f"but products contains {len(products)} records."
        )

    logger.info("Snapshot structure validation passed | Records: %s", record_count)
    return metadata, products

# --------------------------------------------------
# 3. Product-Level Validation
# --------------------------------------------------

def validate_product(
        product: Any,
        record_number: int,
        seen_ids: set 
) -> list[dict]:
    
    """
    Validate one product record.

    Critical errors cause the record to be rejected.
    Warnings do not cause rejection.
    """

    issues = []

    if isinstance(product, dict):
        product_id = product.get("id")
    else:
        product_id = None

    def add_error(field: str, message: str) -> None:
        issues.append(
            create_issue(record_number, product_id, field, "ERROR", message)
        )

    def add_warning(field: str, message: str) -> None:
        issues.append(
            create_issue(record_number, product_id, field, "WARNING", message)
        )

    # Product must be a dictionary
    if not isinstance(product, dict):
        add_error(
            "product",
            "Product record must be a dictionary."
        )
        return issues

    # Validating product ID
    if type(product_id) is not int or product_id <= 0:
        add_error(
            "id",
            "Product ID must be a positive integer."
        )

    elif product_id in seen_ids:
        add_error(
            "id",
            f"Duplicate product ID: {product_id}."
        )

    else:
        seen_ids.add(product_id)

    # Validating title
    title = product.get("title")
    if not isinstance(title, str) or not title.strip():
        add_error(
            "title",
            "Product title must be a non-empty string."
        )

    elif title != title.strip():
        add_warning(
            "title",
            "Product title contains leading or trailing whitespace."
        )

    # Vatidating category
    category = product.get("category")
    if not isinstance(category, str) or not category.strip():
        add_error(
            "category",
            "Product category must be a non-empty string."
        )

    elif category != category.strip():
        add_warning(
            "category",
            "Product category contains leading or trailing whitespace."
        )

    # Validate price
    price = product.get("price")

    if not is_valid_number(price) or price < 0:
        add_error(
            "price",
            "Product price must be a non-negative number."
        )

    # Validate optional numeric fields
    if "discountPercentage" in product:
        discount = product["discountPercentage"]

        if (
            not is_valid_number(discount)
            or not 0 <= discount <= 100
        ):
            add_warning(
                "discountPercentage",
                "Discount percentage must be between 0 and 100."
            )

    if "rating" in product:
        rating = product["rating"]

        if (
            not is_valid_number(rating)
            or not 0 <= rating <= 5
        ):
            add_warning(
                "rating",
                "Product rating must be between 0 and 5."
            )

    if "stock" in product:
        stock = product["stock"]

        if type(stock) is not int or stock < 0:
            add_warning(
                "stock",
                "Stock must be a non-negative integer."
            )

    if "minimumOrderQuantity" in product:
        minimum_quantity = product["minimumOrderQuantity"]

        if (
            type(minimum_quantity) is not int
            or minimum_quantity < 1
        ):
            add_warning(
                "minimumOrderQuantity",
                "Minimum order quantity must be a positive integer."
            )

    if "weight" in product:
        weight = product["weight"]

        if not is_valid_number(weight) or weight <= 0:
            add_warning(
                "weight",
                "Weight should be a positive number."
            )

    # Validate optional text fields
    if "brand" in product:
        brand = product["brand"]

        if brand is not None and not isinstance(brand, str):
            add_warning(
                "brand",
                "Brand must be a string or null."
            )

        elif isinstance(brand, str) and brand != brand.strip():
            add_warning(
                "brand",
                "Brand contains leading or trailing whitespace."
            )

    if "sku" in product:
        sku = product["sku"]

        if not isinstance(sku, str) or not sku.strip():
            add_warning(
                "sku",
                "SKU should be a non-empty string."
            )

    for field in (
        "description",
        "warrantyInformation",
        "shippingInformation",
        "returnPolicy"
    ):
        if field in product and not isinstance(product[field], str):
            add_warning(
                field,
                f"{field} should be a string."
            )

    # Validate availability status
    allowed_statuses = {
        "In Stock",
        "Low Stock",
        "Out of Stock"
    }

    availability_status = product.get("availabilityStatus")

    if (
        not isinstance(availability_status, str)
        or availability_status not in allowed_statuses
    ):
        add_warning(
            "availabilityStatus",
            "Unknown product availability status."
        )

    # Check consistency between stock and availability
    stock = product.get("stock")

    if (
        type(stock) is int
        and stock >= 0
        and isinstance(availability_status, str)
        and availability_status in allowed_statuses
    ):
        if stock == 0 and availability_status != "Out of Stock":
            add_warning(
                "availabilityStatus",
                "Stock is zero but availability status is not Out of Stock."
            )

        elif stock > 0 and availability_status == "Out of Stock":
            add_warning(
                "availabilityStatus",
                "Availability is Out of Stock but stock is greater than zero."
            )

    # Validate tags
    if "tags" in product:
        tags = product["tags"]

        if (
            not isinstance(tags, list)
            or any(not isinstance(tag, str) for tag in tags)
        ):
            add_warning(
                "tags",
                "Tags must be a list of strings."
            )

    # Validate dimensions
    if "dimensions" in product:
        dimensions = product["dimensions"]

        if not isinstance(dimensions, dict):
            add_warning(
                "dimensions",
                "Dimensions must be a dictionary."
            )

        else:
            for dimension in ("width", "height", "depth"):
                value = dimensions.get(dimension)

                if not is_valid_number(value) or value <= 0:
                    add_warning(
                        f"dimensions.{dimension}",
                        f"Dimension {dimension} should be a positive number."
                )

    # Validate product metadata
    if "meta" in product:
        meta = product["meta"]

        if not isinstance(meta, dict):
            add_warning(
                "meta",
                "Product metadata must be a dictionary."
            )

        else:
            created_at = meta.get("createdAt")
            updated_at = meta.get("updatedAt")

            parsed_created_at = None
            parsed_updated_at = None

            if "createdAt" in meta:
                parsed_created_at = parse_utc_timestamp(created_at)

                if parsed_created_at is None:
                    add_warning(
                        "meta.createdAt",
                        "Creation timestamp must be a valid UTC timestamp."
                    )

            if "updatedAt" in meta:
                parsed_updated_at = parse_utc_timestamp(updated_at)

                if parsed_updated_at is None:
                    add_warning(
                        "meta.updatedAt",
                        "Update timestamp must be a valid UTC timestamp."
                    )

            if (
                parsed_created_at is not None
                and parsed_updated_at is not None
                and parsed_updated_at < parsed_created_at
            ):
                add_warning(
                    "meta.updatedAt",
                    "Update timestamp is earlier than creation timestamp."
                )

            if (
                "barcode" in meta
                and not isinstance(meta["barcode"], str)
            ):
                add_warning(
                    "meta.barcode",
                    "Barcode should be preserved as a string."
                )

            if (
                "qrCode" in meta
                and not is_valid_https_url(meta["qrCode"])
            ):
                add_warning(
                    "meta.qrCode",
                    "QR code must be a valid HTTPS URL."
                )

    # Validate reviews
    if "reviews" in product:
        reviews = product["reviews"]

        if not isinstance(reviews, list):
            add_warning(
                "reviews",
                "Reviews must be a list."
            )

        else:
            for review_index, review in enumerate(reviews):
                review_field = f"reviews[{review_index}]"

                if not isinstance(review, dict):
                    add_warning(
                        review_field,
                        "Review record must be a dictionary."
                    )
                    continue

                review_rating = review.get("rating")

                if (
                    type(review_rating) is not int
                    or not 1 <= review_rating <= 5
                ):
                    add_warning(
                        f"{review_field}.rating",
                        "Review rating must be an integer between 1 and 5."
                    )

                if (
                    "date" in review
                    and parse_utc_timestamp(review["date"]) is None
                ):
                    add_warning(
                        f"{review_field}.date",
                        "Review date must be a valid UTC timestamp."
                    )

                for field in (
                    "comment",
                    "reviewerName",
                    "reviewerEmail"
                ):
                    if (
                        field in review
                        and not isinstance(review[field], str)
                    ):
                        add_warning(
                            f"{review_field}.{field}",
                            f"Review field {field} must be a string."
                        )

    # Validate product image URLs
    if "images" in product:
        images = product["images"]

        if not isinstance(images, list):
            add_warning(
                "images",
                "Images must be a list."
            )

        else:
            for image_index, image_url in enumerate(images):
                if not is_valid_https_url(image_url):
                    add_warning(
                        f"images[{image_index}]",
                        "Image URL must be a valid HTTPS URL."
                    )

    if (
        "thumbnail" in product
        and not is_valid_https_url(product["thumbnail"])
    ):
        add_warning(
            "thumbnail",
            "Thumbnail must be a valid HTTPS URL."
        )

    return issues

# --------------------------------------------------
# 4. Complete Snapshot Validation
# --------------------------------------------------

def validate_snapshot(
    snapshot: Any,
    logger: logging.Logger
) -> dict:
    """
    Validate a complete raw snapshot.

    Snapshot-level errors stop processing.
    Product-level critical errors quarantine individual records.
    Warnings do not cause record rejection.

    Returns a validation report containing accepted and rejected records.
    """

    logger.info("Starting snapshot validation.")

    try:
        metadata, products = validate_snapshot_structure(
            snapshot=snapshot,
            logger=logger
        )

    except ValueError as error:
        logger.error("Snapshot-level validation failed: %s", error)
        raise

    accepted_records = []
    accepted_record_numbers = []
    rejected_records = []
    all_issues = []
    seen_ids = set()

    for index, product in enumerate(products, start=1):

        product_issues = validate_product(
            product=product,
            record_number=index,
            seen_ids=seen_ids
        )

        all_issues.extend(product_issues)

        errors = [
            issue for issue in product_issues
            if issue["severity"] == "ERROR"
        ]

        warnings = [
            issue for issue in product_issues
            if issue["severity"] == "WARNING"
        ]

        if errors:
            rejected_records.append(
                {
                    "record_number": index,
                    "product": product,
                    "errors": errors,
                    "warnings": warnings
                }
            )

        else:
            accepted_records.append(product)
            accepted_record_numbers.append(index)

    warning_count = sum(
        issue["severity"] == "WARNING"
        for issue in all_issues
    )

    error_count = sum(
        issue["severity"] == "ERROR"
        for issue in all_issues
    )

    summary = {
        "total_records": len(products),
        "accepted_records": len(accepted_records),
        "rejected_records": len(rejected_records),
        "warning_count": warning_count,
        "error_count": error_count
    }

    validation_report = {
        "metadata": metadata,
        "accepted_records": accepted_records,
        "accepted_record_numbers": accepted_record_numbers,
        "rejected_records": rejected_records,
        "issues": all_issues,
        "summary": summary
    }

    # Log individual validation issues
    for issue in all_issues:

        log_message = (
            "Validation %s | Record: %s | Product ID: %s | "
            "Field: %s | %s"
        )

        log_arguments = (
            issue["severity"],
            issue["record_number"],
            issue["product_id"],
            issue["field"],
            issue["message"]
        )

        if issue["severity"] == "ERROR":
            logger.error(log_message, *log_arguments)

        else:
            logger.warning(log_message, *log_arguments)

    logger.info(
        "Snapshot validation completed | "
        "Total: %s | Accepted: %s | Rejected: %s | "
        "Warnings: %s | Errors: %s",
        summary["total_records"],
        summary["accepted_records"],
        summary["rejected_records"],
        summary["warning_count"],
        summary["error_count"]
    )

    return validation_report



    