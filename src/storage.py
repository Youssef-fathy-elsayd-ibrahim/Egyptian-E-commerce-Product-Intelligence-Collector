import json
import logging
from datetime import datetime, timezone
from pathlib import Path


# Raw data Saving
def save_raw_data(
        products: list[dict],
        source_url: str,
        logger: logging.Logger,
        output_dir: Path | None = None
) -> Path:
    """
    Save collected product records as a raw JSON snapshot.

    The original product records are preserved without
    cleaning or transformation.

    Args:
        products: Collected product records from the API.
        source_url: URL of the data source.
        logger: Configured project logger.
        output_dir: Optional directory for saving raw snapshots.
    
    Returns:
        Path: Path to the generated JSON snapshot.
    """

    # Determine the raw data dirctory
    if output_dir is None:
        project_root = Path(__file__).resolve().parent.parent
        output_dir = project_root / "data" / "raw"

    # Create the directory if it does not exist
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate a UTC collection timestamp
    collected_at = datetime.now(timezone.utc)
    collected_at_iso = collected_at.isoformat(timespec="microseconds").replace("+00:00", "Z")

    # Generate a timestamp-based file
    timestamp  = collected_at.strftime("%Y%m%dT%H%M%S_%fZ")

    file_name = f"products_{timestamp}.json"
    output_path = output_dir / file_name

    # Preparing the snapshot
    snapshot = {
        "metadata": {
            "source_url": source_url,
            "collected_at_utc": collected_at_iso,
            "record_count": len(products)
        },
        "products": products
    }


    # Write the snapshot as UTF-8 JSON
    with output_path.open("w",encoding="utf-8") as file:
        json.dump(
            snapshot,
            file,
            ensure_ascii=False,
            indent=4
        )

        file.write("\n")

    logger.info(
        "Raw data saved successfully | Records: %s | File: %s",
        len(products),
        output_path
    )

    return output_path





# Accepted (Validated) data saving
def save_accepted_records(
        accepted_records: list[dict],
        source_record_numbers: list[int],
        source_metadata: dict,
        raw_snapshot_path: Path,
        logger: logging.Logger,
        output_dir: Path | None=None
) -> Path:
    """
    Save validated and accepted product records as a JSON checkpoint.

    The original accepted product records are preserved without
    cleaning or transformation.

    Args:
        accepted_records: Products accepted by the data validator.
        source_record_numbers: Original positions of accepted records
        in the raw snapshot.
        source_metadata: Metadata from the validated raw snapshot.
        raw_snapshot_path: Path to the original raw JSON snapshot.
        logger: Configured project logger.
        output_dir: Optional directory for saving the checkpoint.

    Returns:
        Path: Path to the generated checkpoint.
    """

    # Step 1: Validate input structure.

    if not isinstance(accepted_records, list):
        raise TypeError("Accepted records must be a list.")
    if not isinstance(source_record_numbers, list):
        raise TypeError("Source record numbers must be a list.")
    if not isinstance(source_metadata, dict):
        raise TypeError("Source metadata must be a dictionary.")
    if any(not isinstance(product, dict) for product in accepted_records):
        raise TypeError("Every accepted product must be a dictionary.")

    # Step 2: Validate record linage.

    if len(accepted_records) != len(source_record_numbers):
        raise ValueError("Source record numbers must match the number of accepted records.")
    if any(type(number) is not int for number in source_record_numbers):
        raise TypeError("Source record numbers must be integers.")
    if any(number <= 0 for number in source_record_numbers):
        raise ValueError("Source record numbers must be positive integers.")
    if len(set(source_record_numbers)) != len(source_record_numbers):
        raise ValueError("Source record numbers must be unique.")


    # Step 3: Validate source metadata.

    source_url = source_metadata.get("source_url")
    raw_collected_at = source_metadata.get("collected_at_utc")
    raw_record_count = source_metadata.get("record_count")

    if not isinstance(source_url, str) or not source_url:
        raise ValueError("Source URL is missing from source metadata.")
    if not isinstance(raw_collected_at, str) or not raw_collected_at:
        raise ValueError("Raw collection timestamp is missing from source metadata.")
    if type(raw_record_count) is not int or raw_record_count < 0:
        raise ValueError("Raw record count must be a non-negative integer.")
    if any(number > raw_record_count for number in source_record_numbers):
        raise ValueError("A source record number exceeds the raw snapshot record count.")

    # Step 4: Confirm that the raw snapshot exists.

    if not raw_snapshot_path.is_file():
        raise FileNotFoundError(f"Raw snapshot does not exist: {raw_snapshot_path}")


    # Step 5: Determine the validated data direcotory.
    if output_dir is None:
        project_root = Path(__file__).resolve().parent.parent
        output_dir = project_root / "data" / "validated"

    output_dir.mkdir(parents=True, exist_ok=True)



    # Step 6: Generate checkpoint timestamp and file name.

    checkpoint_created_at = datetime.now(timezone.utc)
    checkpoint_created_at_iso = (checkpoint_created_at.isoformat(timespec="microseconds").replace("+00:00", "Z"))
    timestamp = checkpoint_created_at.strftime("%Y%m%dT%H%M%S_%fZ")
    file_name = f"accepted_products_{timestamp}.json"
    output_path = output_dir / file_name


    # Step 7: Prepare checkpoint metadata and records.

    checkpoint = {
        "metadata": {
            "source_url": source_url,
            "raw_snapshot_file": raw_snapshot_path.name,
            "raw_collected_at_utc": raw_collected_at,
            "checkpoint_created_at_utc": checkpoint_created_at_iso,
            "raw_record_count": raw_record_count,
            "accepted_record_count": len(accepted_records),
            "source_record_numbers": source_record_numbers,
            "validation_rules_version": "1.0"
        },
        "products": accepted_records
    }


    # Step 8: Write checkpoint as UTF-8 JSON.

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            checkpoint,
            file,
            ensure_ascii=False,
            indent=4
        )
        file.write("\n")

    logger.info(
        "Accepted records checkpoint saved successfully | Accepted: %s / %s | File: %s",
        len(accepted_records),
        raw_record_count,
        output_path)

    return output_path
        


# Cleaned data saving
def save_cleaned_data(
        cleaned_records: list[dict],
        cleaning_issues: list[dict],
        checkpoint_metadata: dict,
        accepted_checkpoint_path: Path,
        logger: logging.Logger,
        output_dir: Path | None = None
) -> Path:
    """
    Save cleaned product records as a JSON dataset.

    Preserve nested product data and original source record lineage.

    Args:
        cleaned_records: Product records returned by clean_products().
        cleaning_issues: Issues identified during data cleaning.
        checkpoint_metadata: Metadata from the accepted checkpoint.
        accepted_checkpoint_path: Path to the accepted checkpoint.
        logger: Configured project logger.
        output_dir: Optional directory for saving cleaned data.

    Returns:
        Path: Path to the generated cleaned dataset.
    """

    # Step 1: Validate input types.

    if not isinstance(cleaned_records, list):
        raise TypeError("Cleaned records must be a list.")

    if not isinstance(cleaning_issues, list):
        raise TypeError("Cleaning issues must be a list.")

    if not isinstance(checkpoint_metadata, dict):
        raise TypeError("Checkpoint metadata must be a dictionary.")

    if not isinstance(accepted_checkpoint_path, Path):
        raise TypeError("Accepted checkpoint path must be a Path object.")

    if any(not isinstance(product, dict) for product in cleaned_records):
        raise TypeError("Every cleaned product must be a dictionary.")

    if any(not isinstance(issue, dict) for issue in cleaning_issues):
        raise TypeError("Every cleaning issue must be a dictionary.")

    # Step 2: Validate required checkpoint metadata.

    required_text_fields = [
        "source_url",
        "raw_snapshot_file",
        "raw_collected_at_utc",
        "checkpoint_created_at_utc",
        "validation_rules_version"
    ]

    for field in required_text_fields:
        value = checkpoint_metadata.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Required checkpoint metadata field is missing or invalid: {field}.")

    raw_record_count = checkpoint_metadata.get("raw_record_count")
    accepted_record_count = checkpoint_metadata.get("accepted_record_count")

    if type(raw_record_count) is not int or raw_record_count < 0:
        raise ValueError("Raw record count must be a non-negative integer.")

    if type(accepted_record_count) is not int or accepted_record_count < 0:
        raise ValueError("Accepted record count must be a non-negative integer.")

    # Step 3: Validate record lineage.

    source_record_numbers = checkpoint_metadata.get("source_record_numbers")

    if not isinstance(source_record_numbers, list):
        raise TypeError("Source record numbers must be a list.")

    if len(source_record_numbers) != len(cleaned_records):
        raise ValueError("Source record numbers must match the number of cleaned records.")

    if any(type(number) is not int for number in source_record_numbers):
        raise TypeError("Source record numbers must be integers.")

    if any(number <= 0 for number in source_record_numbers):
        raise ValueError("Source record numbers must be positive integers.")

    if len(set(source_record_numbers)) != len(source_record_numbers):
        raise ValueError("Source record numbers must be unique.")

    if any(number > raw_record_count for number in source_record_numbers):
        raise ValueError("A source record number exceeds the raw snapshot record count.")

    # Step 4: Check record count consistency.

    if accepted_record_count != len(cleaned_records):
        raise ValueError("Accepted record count does not match the cleaned records.")

    # Step 5: Confirm that the accepted checkpoint exists.

    if not accepted_checkpoint_path.is_file():
        raise FileNotFoundError(f"Accepted checkpoint does not exist: {accepted_checkpoint_path}")

    # Step 6: Determine the processed data directory.

    if output_dir is None:
        project_root = Path(__file__).resolve().parent.parent
        output_dir = project_root / "data" / "processed"

    output_dir.mkdir(parents=True, exist_ok=True)

    # Step 7: Generate cleaning timestamp and file name.

    cleaned_at = datetime.now(timezone.utc)

    cleaned_at_iso = (cleaned_at.isoformat(timespec="microseconds").replace("+00:00", "Z"))

    timestamp = cleaned_at.strftime("%Y%m%dT%H%M%S_%fZ")

    file_name = f"cleaned_products_{timestamp}.json"
    output_path = output_dir / file_name

    # Step 8: Prepare the cleaned dataset.

    cleaned_dataset = {
        "metadata": {
            "source_url": checkpoint_metadata["source_url"],
            "raw_snapshot_file": checkpoint_metadata["raw_snapshot_file"],
            "accepted_checkpoint_file": accepted_checkpoint_path.name,
            "raw_collected_at_utc": checkpoint_metadata["raw_collected_at_utc"],
            "checkpoint_created_at_utc": checkpoint_metadata["checkpoint_created_at_utc"],
            "cleaned_at_utc": cleaned_at_iso,
            "raw_record_count": raw_record_count,
            "accepted_record_count": accepted_record_count,
            "cleaned_record_count": len(cleaned_records),
            "cleaning_issue_count": len(cleaning_issues),
            "source_record_numbers": list(source_record_numbers),
            "validation_rules_version": checkpoint_metadata["validation_rules_version"],
            "cleaning_rules_version": "1.0"
        },
        "products": cleaned_records
    }

    # Step 9: Write the cleaned dataset as UTF-8 JSON.

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            cleaned_dataset,
            file,
            ensure_ascii=False,
            indent=4
        )
        file.write("\n")

    logger.info(
        "Cleaned dataset saved successfully | Records: %s | "
        "Cleaning issues: %s | File: %s",
        len(cleaned_records),
        len(cleaning_issues),
        output_path
    )

    return output_path





# Unified Data Quality Report Saving
def save_quality_report(
        report: dict,
        logger: logging.Logger,
        output_dir: Path | None=None
) -> Path:
    """
    Save the unified data quality report as a JSON file.

    The report contains already-generated results from:
    - Data validation.
    - Data cleaning.
    - Data quality assessment.

    This function only prepares the report metadata
    and saves the report to disk.

    Args:
        report: The unified data quality report.
        logger: Configured project logger.
        output_dir: Optional directory for saving the report.

    Returns:
        Path: Path to the generated report.
    """

    # Step 1: Validate the report input.

    if not isinstance(report, dict):
        raise TypeError("Quality report must be a dictionary.")

    report_metadata = report.get("report_metadata")

    if not isinstance(report_metadata, dict):
        raise ValueError("Report metadata must be a dictionary.")



    # Step 2: Determine the reports directory.
    if output_dir is None:
        project_root = Path(__file__).resolve().parent.parent
        output_dir = project_root / "data" / "reports"

    output_dir.mkdir(parents=True, exist_ok=True)


    # Step 3: Generate report timestamp and file name.
    generated_at = datetime.now(timezone.utc)
    generated_at_iso = (generated_at.isoformat(timespec="microseconds").replace("+00:00", "Z"))
    timestamp = generated_at.strftime("%Y%m%dT%H%M%S_%fZ")
    file_name = f"data_quality_report_{timestamp}.json"
    output_path = output_dir / file_name


    # Step 4: Prepare the report metadata.
    report_to_save = {
        **report,
        "report_metadata": {
            **report_metadata,
            "generated_at_utc": generated_at_iso
        }
    }



    # Step 5: Write the unified report as UTF-8 JSON.
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            report_to_save,
            file,
            ensure_ascii=False,
            indent=4
        )
        file.write("\n")





    # Step 6: Log successful report creation.
    logger.info(
        "Unified data quality report saved successfully | File: %s",
        output_path
    )


    return output_path

