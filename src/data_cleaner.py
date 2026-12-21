from typing import Any
from copy import deepcopy


def clean_text(value: Any) -> Any:
    """
    Remove leading and trailing whitespace from string values.

    Non-string values are returned unchanged.
    """
    if not isinstance(value, str):
        return value
    return value.strip()

def clean_optional_text(value: Any) -> Any:
    """
    Clean optional text values.

    Whitespace-only strings are normalized to None.
    Non-string values are returned unchanged.
    """
    cleaned_value = clean_text(value=value)
    if isinstance(cleaned_value, str) and not cleaned_value:
        return None
    return cleaned_value

def _create_cleaning_issue(
        field: str,
        action: str,
        message: str,
        original_value: Any,
        cleaned_value: Any,
        item_index: int | None = None,
        duplicate_of_index: int | None = None
) -> dict[str, Any]:
    # Create a structure data-cleaning issue.
    issue = {
        "severity": "WARNING",
        "field": field,
        "action": action,
        "message": message,
        "original_value": original_value,
        "cleaned_value": cleaned_value,
    }

    if item_index is not None:
        issue["item_index"] = item_index

    if duplicate_of_index is not None:
        issue["duplicate_of_index"] = duplicate_of_index

    return issue

def clean_tags(value: Any) -> tuple[list[str], list[dict[str, Any]]]:
    """
    Clean and standardize product tags.

    Returns:
        A tuple containing:
        - The cleaned list of string tags.
        - A list of structured cleaning issues.
    """

    cleaned_tags: list[str] = []
    cleaning_issues: list[dict[str, Any]] = []


    # Step 1: Normalizing the input into list.
    if isinstance(value, list):
        source_tags = value
        was_scalar = False

    elif isinstance(value, str) or (isinstance(value,(int, float)) and not isinstance(value, bool)):
        source_tags = [value]
        was_scalar  = True

    elif value is None:
        issue = _create_cleaning_issue(
            field="tags",
            action="normalized_none_to_empty_list",
            message="Tags value was None and normalized to an empty list.",
            original_value=value,
            cleaned_value=[]
        )
        return [],[issue]

    else:
        issue = _create_cleaning_issue(
            field="tags",
            action="removed_unsupported_tags_value",
            message="Unsupported tags value was normalized to an empty list.",
            original_value=value,
            cleaned_value=[]
        )
        return [], [issue]
    

    # Step 2: Clean individual tag values.
    first_seen_indices: dict[str, int] = {}

    for index, original_tag in enumerate(source_tags):
        if isinstance(original_tag, str):
            cleaned_tag = clean_text(original_tag)

            if not cleaned_tag:
                cleaning_issues.append(
                    _create_cleaning_issue(
                        field="tags",
                        action="removed_empty_tag",
                        message="Empty tag was removed after text cleaning.",
                        original_value=original_tag,
                        cleaned_value="",
                        item_index=index
                    )
                )
                continue

            if cleaned_tag != original_tag:
                cleaning_issues.append(
                    _create_cleaning_issue(
                        field="tags",
                        action="trimmed_tag_whitespace",
                        message="Leading or trailing whitespace was removed.",
                        original_value=original_tag,
                        cleaned_value=cleaned_tag,
                        item_index=index
                    )
                )

        elif isinstance(original_tag, (int, float)) and not isinstance(original_tag, bool):
            cleaned_tag = str(original_tag)
            cleaning_issues.append(
                _create_cleaning_issue(
                    field="tags",
                    action="converted_tag_to_string",
                    message="Numeric tag value was converted to a string.",
                    original_value=original_tag,
                    cleaned_value=cleaned_tag,
                    item_index=index
                )
            )

        else:
            cleaning_issues.append(
                _create_cleaning_issue(
                    field="tags",
                    action="removed_unsupported_tag",
                    message="Unsupported tag item was removed.",
                    original_value=original_tag,
                    cleaned_value=None,
                    item_index=index
                )
            )
            continue

        # Step 3: Detect duplicates without removing them.
        if cleaned_tag in first_seen_indices:
            cleaning_issues.append(
                _create_cleaning_issue(
                    field="tags",
                    action="duplicate_tag_detected_retained",
                    message="Duplicate tag detected and retained.",
                    original_value=original_tag,
                    cleaned_value=cleaned_tag,
                    item_index=index,
                    duplicate_of_index=first_seen_indices[cleaned_tag]
                )
            )
        else:
            first_seen_indices[cleaned_tag] = index
        cleaned_tags.append(cleaned_tag)


    # Step 4: Record scalar-to-list normalization.
    if was_scalar:
        cleaning_issues.insert(
            0,
            _create_cleaning_issue(
                field="tags",
                action="normalized_scalar_to_list",
                message="A scalar tags value was wrapped in a list.",
                original_value=value,
                cleaned_value=cleaned_tags
            )
        )

    return cleaned_tags, cleaning_issues


def clean_product_text_fields(
        product: dict[str, Any]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """
    Clean selected text fields in a product without modifying
    the original product.

    Returns:
        A tuple containing:
        - An independent cleaned product dictionary.
        - A list of structured cleaning issues.
    """

    if not isinstance(product, dict):
        raise TypeError("Product must be a dictionary.")

    cleaned_product = deepcopy(product)
    cleaning_issues: list[dict[str, Any]] = []

    # Step 1: Clean standard text fields.
    text_fields = ("title", "description", "category", "sku")

    for field in text_fields:
        if field not in cleaned_product:
            continue

        original_value = cleaned_product[field]
        cleaned_value = clean_text(original_value)

        if not isinstance(original_value, str):
            if original_value is not None:
                cleaning_issues.append(
                    _create_cleaning_issue(
                        field=field,
                        action="preserved_unexpected_text_type",
                        message=(
                            f"Expected a string but received "
                            f"{type(original_value).__name__}; "
                            "original value was preserved."
                        ),
                        original_value=original_value,
                        cleaned_value=original_value
                    )
                )
            continue

        if cleaned_value != original_value:
            cleaned_product[field] = cleaned_value

            cleaning_issues.append(
                _create_cleaning_issue(
                    field=field,
                    action="trimmed_text_whitespace",
                    message="Leading or trailing whitespace was removed.",
                    original_value=original_value,
                    cleaned_value=cleaned_value
                )
            )

    # Step 2: Clean the optional brand field
    if "brand" not in cleaned_product:
        cleaned_product["brand"] = None

        cleaning_issues.append(
            _create_cleaning_issue(
                field="brand",
                action="normalized_missing_optional_text_to_none",
                message="Missing brand field was normalized to None.",
                original_value=None,
                cleaned_value=None
            )
        )

    else:
        original_brand = cleaned_product["brand"]

        if isinstance(original_brand, str):
            cleaned_brand = clean_optional_text(original_brand)

            if cleaned_brand != original_brand:
                cleaned_product["brand"] = cleaned_brand
            
                if cleaned_brand is None:
                    action = "normalized_empty_optional_text_to_none"
                    message = "Empty optional text value was normalized to None."
                else:
                    action = "trimmed_text_whitespace"
                    message = "Leading or trailing whitespace was removed."
            
                cleaning_issues.append(
                    _create_cleaning_issue(
                        field="brand",
                        action=action,
                        message=message,
                        original_value=original_brand,
                        cleaned_value=cleaned_brand
                    )
                )

        elif original_brand is not None:
            cleaning_issues.append(
                _create_cleaning_issue(
                    field="brand",
                    action="preserved_unexpected_text_type",
                    message=(
                        f"Expected a string but received "
                        f"{type(original_brand).__name__}; "
                        "original value was preserved."
                    ),
                    original_value=original_brand,
                    cleaned_value=original_brand
                )
            )


    # Step 3: Clean product tags.
    if "tags" in cleaned_product:
        original_tags = cleaned_product["tags"]
        cleaned_tags, tag_issues = clean_tags(value=original_tags)
        cleaned_product["tags"] = cleaned_tags
        cleaning_issues.extend(tag_issues)

        
    return cleaned_product, cleaning_issues


def clean_products(
        products: list[dict[str, Any]],
        source_record_numbers: list[int] | None=None
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """
    Clean a collection of product records.

    Each product is cleaned independently using
    clean_product_text_fields().

    Returns:
        A tuple containing:
        - A list of cleaned product dictionaries.
        - A list of cleaning issues enriched with record context.
    """

    if not isinstance(products, list):
        raise TypeError("Products must be a list.")

    # Validate original source record numbers.
    if source_record_numbers is None:
        source_record_numbers = list(
            range(1, len(products) + 1)
        )

    else:
        if not isinstance(source_record_numbers, list):
            raise TypeError(
                "Source record numbers must be a list."
            )

        if len(source_record_numbers) != len(products):
            raise ValueError(
                "Source record numbers must match "
                "the number of products."
            )

        if any(
            type(number) is not int or number <= 0
            for number in source_record_numbers
        ):
            raise ValueError(
                "Source record numbers must be positive integers."
            )

        if len(set(source_record_numbers)) != len(source_record_numbers):
            raise ValueError(
                "Source record numbers must be unique."
            )

    cleaned_products: list[dict[str, Any]] = []
    all_cleaning_issues: list[dict[str, Any]] = []

    for product, record_number in zip(products, source_record_numbers):
        if not isinstance(product, dict):
            raise TypeError(f"Product at record {record_number} must be a dictionary.")

        cleaned_product, product_issues = clean_product_text_fields(product=product)

        cleaned_products.append(cleaned_product)

        for issue in product_issues:
            enriched_issue = {
                **issue,
                "record_number": record_number,
                "product_id": product.get("id")
            }

            all_cleaning_issues.append(enriched_issue)

    return cleaned_products, all_cleaning_issues





