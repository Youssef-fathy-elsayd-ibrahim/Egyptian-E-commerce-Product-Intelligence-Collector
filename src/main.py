import requests
import logging
from src.api_client import get_json
from src.logger_config import setup_logger
from src.storage import (
    save_raw_data,
     save_accepted_records,
     save_cleaned_data,
     save_quality_report
)
from src.data_loader import (
    load_raw_snapshot,
    inspect_raw_snapshot,
    load_accepted_checkpoint,
    load_cleaned_dataset
)
from src.data_validator import validate_snapshot
from src.data_cleaner import clean_products
from src.data_quality import assess_data_quality
from src.data_exporter import export_analysis_data


# API Configuration
API_URL = "https://dummyjson.com/products"
LIMIT = 50

def fetch_products(session: requests.Session, logger: logging.Logger) -> list[dict]:
    """Collect all product pages from the API."""
        
    all_products = []
    skip = 0
    total = None

    logger.info("\n" + "-"*50 + "\n------ Starting product collection process -------\n" + "-"*50)

    while total is None or skip < total:
        params = {
            "limit": LIMIT,
            "skip": skip,
        }

        #Centeralized API request
        data = get_json(session=session, url=API_URL,params=params,logger=logger,timeout=20)

        #Extract API response for products data
        products = data["products"]


        if total is None:
            total = data["total"]
            logger.info("Total products available: %s", total)
                                
        if not products:
            raise ValueError(
                 f"Unexpected empty page at skip={skip}."
                 f"Expected {total} products, collected {len(all_products)}."
            )
                
        all_products.extend(products)
        skip += len(products)
        logger.info("Page collected | Retrieved: %s | Total Collected: %s / %s", len(products), len(all_products), total)


    #Basic collection completeness check
    if len(all_products) != total:
         raise ValueError(
              f"Incomplete Collection: Expected {total}, "
              f"Collected {len(all_products)}."
         )


    logger.info("Product Collection Completed Successfully.")

    return all_products


def main():
    logger = setup_logger()

    try:
        #Create one reusable HTTP session
        with requests.Session() as session:
            all_products = fetch_products(session=session, logger=logger)

        # Saving collected records as a raw JSON snapshot and capture its path
        raw_file_path = save_raw_data(
            products=all_products,
            source_url=API_URL,
            logger=logger
        )

        # Load the saved raw snapshot from disk
        raw_snapshot = load_raw_snapshot(
            file_path=raw_file_path,
            logger=logger
            )

        # Inspect the loaded snapshot structure
        inspect_raw_snapshot(
            snapshot=raw_snapshot,
            logger=logger
        )

        # Validate snapshot structure and product records
        validation_report = validate_snapshot(
            snapshot=raw_snapshot,
            logger=logger
        )

        # Save accepted records as a validated checkpoint.
        accepted_checkpoint_path = save_accepted_records(
            accepted_records= validation_report["accepted_records"],
            source_record_numbers= validation_report["accepted_record_numbers"],
            source_metadata= validation_report["metadata"],
            raw_snapshot_path= raw_file_path,
            logger=logger
        )

        logger.info(
            "Accepted records checkpoint created | Accepted: %s | Rejected: %s | File: %s",
            validation_report["summary"]["accepted_records"],
            validation_report["summary"]["rejected_records"],
            accepted_checkpoint_path
        )



        # Load the accepted records checkpoint.
        checkpoint = load_accepted_checkpoint(
            file_path=accepted_checkpoint_path,
            logger=logger
        )

        # Extract accepted products and their original source record numbers.
        accepted_products = checkpoint["products"]
        source_record_numbers = checkpoint["metadata"]["source_record_numbers"]

        # Clean accepted productswhile preserving source record lineage.
        cleaned_products, cleaning_issues = clean_products(
            products=accepted_products,
            source_record_numbers=source_record_numbers
        )

        logger.info(
            "Accepted checkpoint loaded successfully | Products: %d",
            len(accepted_products)
        )
        logger.info(
            "Data cleaning completed | Input records: %d | Cleaned records: %d | Cleaning issues: %d",
            len(accepted_products),
            len(cleaned_products),
            len(cleaning_issues)
        )


        # Save cleaned products as a processed JSON dataset.
        cleaned_dataset_path = save_cleaned_data(
            cleaned_records=cleaned_products,
            cleaning_issues=cleaning_issues,
            checkpoint_metadata=checkpoint["metadata"],
            accepted_checkpoint_path=accepted_checkpoint_path,
            logger=logger
        )
        logger.info(
            "Cleaned dataset created successfully | Records: %d | File: %s",
            len(cleaned_products),
            cleaned_dataset_path
        )


        # Load the cleaned dataset from disk.
        cleaned_dataset = load_cleaned_dataset(
            file_path=cleaned_dataset_path,
            logger=logger
        )

        # Extract the cleaned products from the loaded dataset.
        loaded_cleaned_products = cleaned_dataset["products"]

        logger.info(
            "Cleaned dataset loaded successfully | Products: %d",
            len(loaded_cleaned_products)
        )







        # Assess the quality of the reloaded cleaned dataset.
        quality_report = assess_data_quality(
            cleaned_dataset=cleaned_dataset,
            logger=logger
        )

        # Extract the quality assessment summary.
        quality_summary = quality_report["summary"]

        logger.info("\n----- Data Quality Assessment Results -----")

        logger.info(
            "Products: %d | Total Checks: %d | Passed: %d | Failed: %d | Total Issues: %d",
            quality_summary["total_products"],
            quality_summary["total_checks"],
            quality_summary["passed_checks"],
            quality_summary["failed_checks"],
            quality_summary["total_issues"]
        )

        # Log the number of issues by severity.
        issues_by_severity = quality_summary["issues_by_severity"]

        logger.info(
            "Quality Issues | Errors: %d | Warnings: %d",
            issues_by_severity.get("error", 0),
            issues_by_severity.get("warning", 0)
        )

        # Log the result of each individual quality check.
        for check in quality_report["checks"]:
            logger.info(
                "Quality Check | %s | Status: %s | Checked: %d | Failed: %d",
                check["check_id"],
                check["status"],
                check["checked_records"],
                check["failed_records"]
            )

        if quality_summary["failed_checks"] > 0:
            logger.warning(
                "Data Quality Assessment completed with %d failed checks.",
                quality_summary["failed_checks"]
            )
        else:
            logger.info("All Data Quality checks passed.")

        logger.info("----- End of Data Quality Assessment -----\n")




        # -----------------------------------------
        # Build the Unified Data Quality Report
        # -----------------------------------------
        validation_summary = validation_report["summary"]
        cleaned_metadata = cleaned_dataset["metadata"]




        # Build ----> cleaning summary from existing cleaning results.
        cleaning_summary = {
            "input_records": len(accepted_products),
            "cleaned_records": len(loaded_cleaned_products),
            "total_issues": len(cleaning_issues),
            "issues_by_severity": {
                "error": sum(
                    issue.get("severity", "").upper() == "ERROR"
                    for issue in cleaning_issues
                ),
                "warning": sum(
                    issue.get("severity", "").upper() == "WARNING"
                    for issue in cleaning_issues
                )
            }
        }

        # Combine the results generated by previous pipeline stages.
        unified_quality_report = {
            "report_metadata": {
                "report_type": "unified_data_quality_report",
                "report_version": "1.0"
            },

            "pipeline_metadata": {
                "source_url": cleaned_metadata["source_url"],
                "raw_snapshot_file": raw_file_path.name,
                "accepted_checkpoint_file": accepted_checkpoint_path.name,
                "cleaned_dataset_file": cleaned_dataset_path.name,
                "raw_collected_at_utc": cleaned_metadata["raw_collected_at_utc"],
                "checkpoint_created_at_utc": cleaned_metadata["checkpoint_created_at_utc"],
                "cleaned_at_utc": cleaned_metadata["cleaned_at_utc"],
                "validation_rules_version": cleaned_metadata["validation_rules_version"],
                "cleaning_rules_version": cleaned_metadata["cleaning_rules_version"]
            },

            "validation": {
                "summary": validation_summary,
                "issues": validation_report["issues"]
            },

            "cleaning": {
                "summary": cleaning_summary,
                "issues": cleaning_issues
            },

            "data_quality": {
                "summary": quality_report["summary"],
                "metrics": quality_report["metrics"],
                "checks": quality_report["checks"],
                "issues": quality_report["issues"]
            }
        }




        # -----------------------------------------
        # Save the Unified Data Quality Report
        # -----------------------------------------
        unified_report_path = save_quality_report(
            report=unified_quality_report,
            logger=logger
        )

        logger.info(
            "Unified Data Quality Report created successfully | File: %s",
            unified_report_path
        )





        # Export analysis-ready data.
        export_paths = export_analysis_data(
            cleaned_dataset=cleaned_dataset,
            logger=logger
        )

        logger.info(
            "Products CSV: %s",
            export_paths["products"]
        )
        
        logger.info(
            "Reviews CSV: %s",
            export_paths["reviews"]
        )





        #Inspect Collected results
        product_ids = [product["id"] for product in all_products]
        unique_ids = set(product_ids)

        logger.info("\n----- Start Collection Inspection -----")
        logger.info("Total records: %s", len(all_products))
        logger.info("Unique products: %s", len(unique_ids))
        logger.info("Duplicate records: %s",len(all_products) - len(unique_ids))
        logger.info("\n----- End of Collection Inspection -----\n\n")

    except (requests.exceptions.RequestException, ValueError, KeyError, OSError, TypeError):
        logger.exception("Product data pipeline execution failed.\n\n")



if __name__ == "__main__":

    main()