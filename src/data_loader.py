import json 
import logging
from pathlib import Path
from typing import Any



def _load_json_file(
    file_path: Path,
    logger: logging.Logger,
    file_description: str    
) -> Any:
    # Load and parse a JSON file from disk.

    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        logger.exception("Fialed to load %s | File: %s", file_description, file_path)
        raise

    logger.info("%s loaded successfully | File: %s | Root Type: %s", file_description, file_path, type(data).__name__)

    return data



def load_raw_snapshot(
        file_path: Path,
        logger: logging.Logger
) -> Any:
    """
    Load a raw JSON snapshot from disk.

    This function only reads and parses the JSON file.
    It does not validate or transform the snapshot contents.

    Args:
        file_path: Path to the raw JSON snapshot.
        logger: Configured project logger.

    Returns:
        Any: The Python object parsed from the JSON file.
    """

    return _load_json_file(
        file_path=file_path,
        logger=logger,
        file_description="Raw snapshot"
    )

def load_accepted_checkpoint(
        file_path: Path,
        logger: logging.Logger,
) -> dict[str, Any]:
    """
    Load an accepted records checkpoint and validate its structure.

    This function checks checkpoint integrity and lineage metadata.
    It does not repeat product-level data validation.
    """

    # Step 1: Load the JSON file.
    checkpoint = _load_json_file(
        file_path=file_path,
        logger=logger,
        file_description="Accepted records checkpoint"
    )

    # Step 2: Validate the root structure.
    if not isinstance(checkpoint, dict):
        raise ValueError("Invalid checkpoint: root must be a dictionary.")

    metadata = checkpoint.get("metadata")
    products = checkpoint.get("products")

    if not isinstance(metadata, dict):
        raise ValueError("Invalid checkpoint: metadata must be a dictionary.")

    if not isinstance(products, list):
        raise ValueError("Invalid checkpoint: products must be a list.")


    # Step 3: Validate required metadata fields.
    required_text_fields = (
        "source_url",
        "raw_snapshot_file",
        "raw_collected_at_utc",
        "checkpoint_created_at_utc",
        "validation_rules_version"
    )

    for field in required_text_fields:
        value = metadata.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid checkpoint: {field} must be a non-empty string.")



    # Step 4: Validate record counts.
    raw_record_count = metadata.get("raw_record_count")
    accepted_record_count = metadata.get("accepted_record_count")

    if (type(raw_record_count) is not int or raw_record_count < 0):
        raise ValueError("Raw record count must be a non-negative integer.")

    if (type(accepted_record_count) is not int or accepted_record_count < 0):
        raise ValueError("Accepted record count must be a non-negative integer.")

    if accepted_record_count != len(products):
        raise ValueError("Accepted record count does not match the product collection.")


    # Step 5: Validata product record structures.
    if any(not isinstance(product, dict) for product in products):
        raise ValueError("Every accepted product must be a dictionary.")


    # Step 6: Validate original source record numbers.
    source_record_numbers = metadata.get("source_record_numbers")

    if not isinstance(source_record_numbers, list):
        raise ValueError("Source record numbers must be a list.")

    if len(source_record_numbers) != len(products):
        raise ValueError("Source record numbers must match the number of products.")

    if any(type(number) is not int or number <= 0 for number in source_record_numbers):
        raise ValueError("Source record numbers must be positive integers.")

    if len(set(source_record_numbers)) != len(source_record_numbers):
        raise ValueError("Source record numbers must be unique.")

    if any(number > raw_record_count for number in source_record_numbers):
        raise ValueError("A source record number exceeds the raw snapshot record count.")


    logger.info(
        "Accepted checkpoint structure validation passed | Products: %s | Raw records: %s",
        accepted_record_count,
        raw_record_count
    )

    return checkpoint




def load_cleaned_dataset(
        file_path: Path,
        logger: logging.Logger
) -> dict[str, Any]:
    """
    Load a cleaned product dataset and validate its structure.

    This function checks the dataset structure, metadata,
    record counts, and original source record lineage.

    It does not repeat product-level validation or
    post-cleaning quality checks.
    """

    # Step 1: Load the JSON file.
    cleaned_dataset = _load_json_file(
        file_path=file_path,
        logger=logger,
        file_description="Cleaned product dataset"
    ) 



    # Step 2: Validate the root structure.
    if not isinstance(cleaned_dataset, dict):
        raise ValueError("Invalid cleaned dataset: root must be a dictionary.")

    metadata = cleaned_dataset.get("metadata")
    products = cleaned_dataset.get("products")


    if not isinstance(metadata, dict):
        raise ValueError("Invalid cleaned dataset: metadata must be a dictionary.")

    if not isinstance(products, list):\
        raise ValueError("Invalid cleaned dataset: products must be a list.")



    # Step 3: Validate required metadata fields.
    required_text_fields = (
        "source_url",
        "raw_snapshot_file",
        "accepted_checkpoint_file",
        "raw_collected_at_utc",
        "checkpoint_created_at_utc",
        "cleaned_at_utc",
        "validation_rules_version",
        "cleaning_rules_version"
    )

    for field in required_text_fields:
        value = metadata.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid cleaned dataset: {field} must be a non-empty string.")



    # Step 4: Validate record counts.
    count_fields = (
        "raw_record_count",
        "accepted_record_count",
        "cleaned_record_count",
        "cleaning_issue_count"
    )

    for field in count_fields:
        value = metadata.get(field)

        if type(value) is not int or value < 0:
            raise ValueError(
                f"Invalid cleaned dataset: {field} "
                "must be a non-negative integer."
            )

    raw_record_count = metadata["raw_record_count"]
    accepted_record_count = metadata["accepted_record_count"]
    cleaned_record_count = metadata["cleaned_record_count"]

    if accepted_record_count > raw_record_count:
        raise ValueError(
            "Accepted record count cannot exceed raw record count."
        )

    if cleaned_record_count != len(products):
        raise ValueError(
            "Cleaned record count does not match the product collection."
        )

    if accepted_record_count != cleaned_record_count:
        raise ValueError(
            "Accepted record count does not match the cleaned record count."
        )

    # Step 5: Validate product record structures.
    if any(not isinstance(product, dict) for product in products):
        raise ValueError(
            "Every cleaned product must be a dictionary."
        )

    # Step 6: Validate original source record numbers.
    source_record_numbers = metadata.get("source_record_numbers")

    if not isinstance(source_record_numbers, list):
        raise ValueError(
            "Source record numbers must be a list."
        )

    if len(source_record_numbers) != len(products):
        raise ValueError(
            "Source record numbers must match the number of cleaned products."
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

    if any(number > raw_record_count for number in source_record_numbers):
        raise ValueError(
            "A source record number exceeds the raw snapshot record count."
        )

    # Step 7: Log successful structural validation.
    logger.info(
        "Cleaned dataset structure validation passed | "
        "Products: %s | Raw records: %s | Cleaning issues: %s",
        cleaned_record_count,
        raw_record_count,
        metadata["cleaning_issue_count"]
    )

    return cleaned_dataset

        


def inspect_raw_snapshot(
        snapshot: Any,
        logger: logging.Logger
) -> None:
    """
    Inspect the basic structure of a loaded raw snapshot.

    This is a diagnostic operation only.
    It does not modify, clean, or validate the dataset.
    """

    logger.info("Starting Raw Snapshot Inspection.")

    # Inspecting the root object
    logger.info("Snapshot root type: %s", type(snapshot).__name__)

    if not isinstance(snapshot, dict):
        logger.warning(
            "Expected a dictionary at snapshot root."
            "Received: %s",
            type(snapshot).__name__
        )
        return


    # Inspect top-level fields
    logger.info("Snapshot top-level keys: %s",list(snapshot.keys()))


    # Inspect metadata
    metadata = snapshot.get("metadata")

    if isinstance(metadata, dict):
        logger.info("Snapshot metadata fields: %s", list(metadata.keys()))

    else:
        logger.warning("Snapshot metadata is missing or is not a dictionary.")


    # Inspect prodcuts collection
    products = snapshot.get("products")

    if not isinstance(products, list):
        logger.warning("Products collection is missing or is not a list")
        return

    logger.info("Product records count found in this snapshot: %s", len(products))


    # Inspect the first product without modifying it
    if products:
        first_product = products[0]

        if isinstance(first_product, dict):
            logger.info("First product fields: %s", list(first_product.keys()))

        else:
            logger.warning(
                "First product is not a dictionary. "
                "Received: %s",
                type(first_product).__name__
            )

    logger.info("Raw snapshot inspection completed.")