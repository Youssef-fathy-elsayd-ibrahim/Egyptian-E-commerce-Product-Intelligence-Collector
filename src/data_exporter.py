import csv
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# CSV schemas

PRODUCT_COLUMNS = (
    "id",
    "title",
    "description",
    "category",
    "price",
    "discount_percentage",
    "rating",
    "stock",
    "tags",
    "brand",
    "sku",
    "weight",
    "dimension_width",
    "dimension_height",
    "dimension_depth",
    "warranty_information",
    "shipping_information",
    "availability_status",
    "return_policy",
    "minimum_order_quantity",
    "barcode",
    "created_at",
    "updated_at",
    "qr_code",
    "images",
    "thumbnail",
)

REVIEW_COLUMNS = (
    "product_id",
    "review_index",
    "rating",
    "comment",
    "date",
    "reviewer_name",
    "reviewer_email",
)


# Helper functions

def _generate_export_timestamp() -> str:
    """
    Generate a UTC timestamp for exported filenames.
    """
    return datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S_%fZ"
    )


def _serialize_json_field(value: Any) -> str:
    """
    Serialize nested data into a JSON string for CSV storage.

    None values are represented as empty cells.
    """
    if value is None:
        return ""

    return json.dumps(
        value,
        ensure_ascii=False
    )


def _validate_cleaned_dataset(cleaned_dataset: dict) -> list[dict]:
    """
    Validate the basic structure of the cleaned dataset.
    """
    if not isinstance(cleaned_dataset, dict):
        raise TypeError("Cleaned dataset must be a dictionary.")

    products = cleaned_dataset.get("products")

    if not isinstance(products, list):
        raise ValueError(
            "Cleaned dataset must contain a products list."
        )

    for index, product in enumerate(products):
        if not isinstance(product, dict):
            raise TypeError(
                f"Product at index {index} must be a dictionary."
            )

        for field in ("dimensions", "meta", "reviews"):
            value = product.get(field)

            if field in ("dimensions", "meta"):
                if value is not None and not isinstance(value, dict):
                    raise TypeError(
                        f"Product at index {index}: "
                        f"'{field}' must be a dictionary or None."
                    )

            elif not isinstance(value, list):
                raise TypeError(
                    f"Product at index {index}: "
                    "'reviews' must be a list."
                )

        for review_index, review in enumerate(product["reviews"]):
            if not isinstance(review, dict):
                raise TypeError(
                    f"Review at index {review_index} "
                    f"of product at index {index} "
                    "must be a dictionary."
                )

    return products


def _prepare_product_row(product: dict) -> dict:
    """
    Transform a product record into a flat CSV row.
    """
    dimensions = product.get("dimensions") or {}
    meta = product.get("meta") or {}

    return {
        "id": product.get("id"),
        "title": product.get("title"),
        "description": product.get("description"),
        "category": product.get("category"),
        "price": product.get("price"),
        "discount_percentage": product.get("discountPercentage"),
        "rating": product.get("rating"),
        "stock": product.get("stock"),
        "tags": _serialize_json_field(product.get("tags")),
        "brand": product.get("brand"),
        "sku": product.get("sku"),
        "weight": product.get("weight"),
        "dimension_width": dimensions.get("width"),
        "dimension_height": dimensions.get("height"),
        "dimension_depth": dimensions.get("depth"),
        "warranty_information": product.get("warrantyInformation"),
        "shipping_information": product.get("shippingInformation"),
        "availability_status": product.get("availabilityStatus"),
        "return_policy": product.get("returnPolicy"),
        "minimum_order_quantity": product.get("minimumOrderQuantity"),
        "barcode": meta.get("barcode"),
        "created_at": meta.get("createdAt"),
        "updated_at": meta.get("updatedAt"),
        "qr_code": meta.get("qrCode"),
        "images": _serialize_json_field(product.get("images")),
        "thumbnail": product.get("thumbnail"),
    }


def _prepare_review_rows(products: list[dict]) -> list[dict]:
    """
    Transform nested product reviews into independent CSV rows.
    """
    review_rows = []

    for product in products:
        product_id = product.get("id")

        for review_index, review in enumerate(
            product["reviews"],
            start=1
        ):
            review_rows.append({
                "product_id": product_id,
                "review_index": review_index,
                "rating": review.get("rating"),
                "comment": review.get("comment"),
                "date": review.get("date"),
                "reviewer_name": review.get("reviewerName"),
                "reviewer_email": review.get("reviewerEmail"),
            })

    return review_rows



def _write_csv(
        file_path: Path,
        columns: tuple,
        rows: list[dict]
) -> None:
    # Write records to a UTF-8 csv file.

    with file_path.open(mode="w", encoding="utf-8-sig", newline="") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=columns,
            extrasaction="raise"
        )
        writer.writeheader()
        writer.writerows(rows)



# Main export funtion.
def export_analysis_data(
        cleaned_dataset: dict,
        logger: logging.Logger,
        output_dir: Path | None=None
) -> dict[str, Path]:
    """
    Export cleaned product and review data into separate CSV files.

    Products:
        One row per product.

    Reviews:
        One row per review, linked through product_id.

    Returns:
        A dictionary containing the generated file paths.
    """

    products = _validate_cleaned_dataset(cleaned_dataset)

    if output_dir is None:
        output_dir = Path("data") / "exports"
    else:
        output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = _generate_export_timestamp()

    products_path = output_dir / f"products_{timestamp}.csv"
    reviews_path = output_dir / f"reviews_{timestamp}.csv"



    # Prepare product records.
    product_rows = [
        _prepare_product_row(product)
        for product in products
    ]

    # Prepare review records.
    review_rows = _prepare_review_rows(products)

    # Export products.
    _write_csv(
        file_path=products_path,
        columns=PRODUCT_COLUMNS,
        rows=product_rows
    )

    logger.info(
        "Products CSV exported successfully | "
        "Records: %s | File: %s",
        len(product_rows),
        products_path
    )

    # Export reviews.
    _write_csv(
        file_path=reviews_path,
        columns=REVIEW_COLUMNS,
        rows=review_rows
    )

    logger.info(
        "Reviews CSV exported successfully | "
        "Records: %s | File: %s",
        len(review_rows),
        reviews_path
    )

    logger.info(
        "Analysis data export completed successfully."
    )

    return {
        "products": products_path,
        "reviews": reviews_path,
    }

    