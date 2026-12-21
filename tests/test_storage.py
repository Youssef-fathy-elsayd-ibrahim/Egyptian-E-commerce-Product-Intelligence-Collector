# I made ChatGPT Generate this test_storage.py for me to test my code
# To test this run:
# python -m unittest tests.test_storage -v

import json
import logging
import unittest
import tempfile
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from src.storage import (
    save_raw_data,
    save_accepted_records,
    save_cleaned_data,
    save_quality_report
    )


class TestSaveRawData(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.output_dir = (
            Path(self.temp_dir.name) / "data" / "raw"
        )

        self.logger = Mock(spec=logging.Logger)

        self.source_url = "https://dummyjson.com/products"

        self.products = [
            {
                "id": 1,
                "title": "Test Product",
                "price": 100,
                "category": "electronics"
            },
            {
                "id": 2,
                "title": "منتج تجريبي",
                "price": 200,
                "category": "accessories"
            }
        ]

    # ----------------------------------------------
    # 1. Save a valid raw JSON snapshot
    # ----------------------------------------------

    def test_saves_raw_snapshot_and_metadata(self):

        output_path = save_raw_data(
            products=self.products,
            source_url=self.source_url,
            logger=self.logger,
            output_dir=self.output_dir
        )

        self.assertTrue(output_path.exists())
        self.assertEqual(output_path.suffix, ".json")

        with output_path.open("r", encoding="utf-8") as file:
            snapshot = json.load(file)

        metadata = snapshot["metadata"]

        self.assertEqual(metadata["source_url"], self.source_url)
        self.assertEqual(metadata["record_count"], 2)

        self.assertTrue(
            metadata["collected_at_utc"].endswith("Z")
        )

    # ----------------------------------------------
    # 2. Preserve original product records
    # ----------------------------------------------

    def test_preserves_original_product_records(self):

        output_path = save_raw_data(
            products=self.products,
            source_url=self.source_url,
            logger=self.logger,
            output_dir=self.output_dir
        )

        with output_path.open("r", encoding="utf-8") as file:
            snapshot = json.load(file)

        self.assertEqual(
            snapshot["products"],
            self.products
        )

    # ----------------------------------------------
    # 3. Create output directory if it does not exist
    # ----------------------------------------------

    def test_creates_output_directory(self):

        self.assertFalse(self.output_dir.exists())

        output_path = save_raw_data(
            products=self.products,
            source_url=self.source_url,
            logger=self.logger,
            output_dir=self.output_dir
        )

        self.assertTrue(self.output_dir.exists())
        self.assertTrue(output_path.exists())

    # ----------------------------------------------
    # 4. Create a separate file for each collection
    # ----------------------------------------------

    def test_creates_separate_snapshot_files(self):

        first_file = save_raw_data(
            products=self.products,
            source_url=self.source_url,
            logger=self.logger,
            output_dir=self.output_dir
        )

        second_file = save_raw_data(
            products=self.products,
            source_url=self.source_url,
            logger=self.logger,
            output_dir=self.output_dir
        )

        self.assertNotEqual(first_file, second_file)

        json_files = list(self.output_dir.glob("*.json"))

        self.assertEqual(len(json_files), 2)












class TestSaveAcceptedRecords(unittest.TestCase):

    def test_saves_accepted_checkpoint_and_metadata(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            raw_snapshot_path = root / "raw" / "products_test.json"
            raw_snapshot_path.parent.mkdir(parents=True)
            raw_snapshot_path.write_text("{}", encoding="utf-8")

            output_dir = root / "validated"

            accepted_records = [
                {
                    "id": 101,
                    "title": "Samsung Phone",
                    "price": 500
                },
                {
                    "id": 103,
                    "title": "Apple Tablet",
                    "price": 700
                }
            ]

            source_record_numbers = [1, 3]

            source_metadata = {
                "source_url": "https://dummyjson.com/products",
                "collected_at_utc": "2026-12-04T18:00:00Z",
                "record_count": 3
            }

            logger = logging.getLogger("test_storage")

            output_path = save_accepted_records(
                accepted_records=accepted_records,
                source_record_numbers=source_record_numbers,
                source_metadata=source_metadata,
                raw_snapshot_path=raw_snapshot_path,
                logger=logger,
                output_dir=output_dir
            )

            self.assertTrue(output_path.exists())
            self.assertEqual(output_path.parent, output_dir)

            with output_path.open("r", encoding="utf-8") as file:
                checkpoint = json.load(file)

            metadata = checkpoint["metadata"]

            self.assertEqual(
                metadata["source_url"],
                source_metadata["source_url"]
            )

            self.assertEqual(
                metadata["raw_snapshot_file"],
                raw_snapshot_path.name
            )

            self.assertEqual(
                metadata["raw_record_count"],
                3
            )

            self.assertEqual(
                metadata["accepted_record_count"],
                2
            )

            self.assertEqual(
                metadata["source_record_numbers"],
                [1, 3]
            )

            self.assertEqual(
                metadata["validation_rules_version"],
                "1.0"
            )

            self.assertTrue(
                metadata["checkpoint_created_at_utc"].endswith("Z")
            )

            self.assertEqual(
                checkpoint["products"],
                accepted_records
            )


    def test_rejects_mismatched_source_record_numbers(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            raw_snapshot_path = root / "products_test.json"
            raw_snapshot_path.write_text("{}", encoding="utf-8")

            with self.assertRaisesRegex(
                ValueError,
                "must match"
            ):

                save_accepted_records(
                    accepted_records=[
                        {"id": 101},
                        {"id": 102}
                    ],
                    source_record_numbers=[1],
                    source_metadata={
                        "source_url": "https://dummyjson.com/products",
                        "collected_at_utc": "2026-12-04T18:00:00Z",
                        "record_count": 2
                    },
                    raw_snapshot_path=raw_snapshot_path,
                    logger=logging.getLogger("test_storage"),
                    output_dir=root / "validated"
                )


    def test_rejects_missing_raw_snapshot(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            with self.assertRaises(FileNotFoundError):

                save_accepted_records(
                    accepted_records=[{"id": 101}],
                    source_record_numbers=[1],
                    source_metadata={
                        "source_url": "https://dummyjson.com/products",
                        "collected_at_utc": "2026-12-04T18:00:00Z",
                        "record_count": 1
                    },
                    raw_snapshot_path=root / "missing.json",
                    logger=logging.getLogger("test_storage"),
                    output_dir=root / "validated"
                )



class TestSaveCleanedData(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)

        self.accepted_checkpoint_path = (
            self.root / "validated" / "accepted_products_test.json"
        )

        self.accepted_checkpoint_path.parent.mkdir(parents=True)

        self.accepted_checkpoint_path.write_text(
            "{}",
            encoding="utf-8"
        )

        self.output_dir = self.root / "processed"

        self.logger = Mock(spec=logging.Logger)

        self.cleaned_records = [
            {
                "id": 101,
                "title": "Samsung Phone",
                "brand": None,
                "tags": ["phone", "electronics"],
                "reviews": [
                    {
                        "rating": 5,
                        "comment": "Excellent product"
                    }
                ]
            },
            {
                "id": 103,
                "title": "منتج تجريبي",
                "brand": "Test Brand",
                "tags": ["accessories"],
                "dimensions": {
                    "width": 10,
                    "height": 20,
                    "depth": 5
                }
            }
        ]

        self.cleaning_issues = [
            {
                "field": "brand",
                "action": "normalize_missing_value",
                "message": "Missing brand normalized to None."
            }
        ]

        self.checkpoint_metadata = {
            "source_url": "https://dummyjson.com/products",
            "raw_snapshot_file": "products_test.json",
            "raw_collected_at_utc": "2026-12-04T18:00:00Z",
            "checkpoint_created_at_utc": "2026-12-04T18:01:00Z",
            "raw_record_count": 3,
            "accepted_record_count": 2,
            "source_record_numbers": [1, 3],
            "validation_rules_version": "1.0"
        }

    def save_dataset(self, **overrides):

        arguments = {
            "cleaned_records": self.cleaned_records,
            "cleaning_issues": self.cleaning_issues,
            "checkpoint_metadata": self.checkpoint_metadata,
            "accepted_checkpoint_path": self.accepted_checkpoint_path,
            "logger": self.logger,
            "output_dir": self.output_dir
        }

        arguments.update(overrides)

        return save_cleaned_data(**arguments)

    # ----------------------------------------------
    # 1. Save cleaned dataset and metadata
    # ----------------------------------------------

    def test_saves_cleaned_dataset_and_metadata(self):

        output_path = self.save_dataset()

        self.assertTrue(output_path.is_file())
        self.assertEqual(output_path.parent, self.output_dir)
        self.assertEqual(output_path.suffix, ".json")

        with output_path.open("r", encoding="utf-8") as file:
            dataset = json.load(file)

        metadata = dataset["metadata"]

        self.assertEqual(
            metadata["source_url"],
            self.checkpoint_metadata["source_url"]
        )

        self.assertEqual(
            metadata["raw_snapshot_file"],
            self.checkpoint_metadata["raw_snapshot_file"]
        )

        self.assertEqual(
            metadata["accepted_checkpoint_file"],
            self.accepted_checkpoint_path.name
        )

        self.assertEqual(metadata["raw_record_count"], 3)
        self.assertEqual(metadata["accepted_record_count"], 2)
        self.assertEqual(metadata["cleaned_record_count"], 2)
        self.assertEqual(metadata["cleaning_issue_count"], 1)

        self.assertEqual(
            metadata["source_record_numbers"],
            [1, 3]
        )

        self.assertEqual(
            metadata["validation_rules_version"],
            "1.0"
        )

        self.assertEqual(
            metadata["cleaning_rules_version"],
            "1.0"
        )

        self.assertTrue(
            metadata["cleaned_at_utc"].endswith("Z")
        )

    # ----------------------------------------------
    # 2. Preserve complete product records
    # ----------------------------------------------

    def test_preserves_cleaned_product_records(self):

        output_path = self.save_dataset()

        with output_path.open("r", encoding="utf-8") as file:
            dataset = json.load(file)

        self.assertEqual(
            dataset["products"],
            self.cleaned_records
        )

    # ----------------------------------------------
    # 3. Preserve nested structures and Unicode
    # ----------------------------------------------

    def test_preserves_nested_data_and_unicode(self):

        output_path = self.save_dataset()

        with output_path.open("r", encoding="utf-8") as file:
            dataset = json.load(file)

        products = dataset["products"]

        self.assertEqual(
            products[0]["reviews"][0]["comment"],
            "Excellent product"
        )

        self.assertEqual(
            products[1]["dimensions"]["width"],
            10
        )

        self.assertEqual(
            products[1]["title"],
            "منتج تجريبي"
        )

    # ----------------------------------------------
    # 4. Create output directory
    # ----------------------------------------------

    def test_creates_output_directory(self):

        self.assertFalse(self.output_dir.exists())

        output_path = self.save_dataset()

        self.assertTrue(self.output_dir.is_dir())
        self.assertTrue(output_path.is_file())

    # ----------------------------------------------
    # 5. Reject invalid cleaned records
    # ----------------------------------------------

    def test_rejects_non_list_cleaned_records(self):

        with self.assertRaisesRegex(
            TypeError,
            "must be a list"
        ):
            self.save_dataset(cleaned_records="invalid")

    def test_rejects_non_dictionary_product(self):

        with self.assertRaisesRegex(
            TypeError,
            "must be a dictionary"
        ):
            self.save_dataset(
                cleaned_records=[
                    {"id": 101},
                    "invalid"
                ]
            )

    # ----------------------------------------------
    # 6. Reject invalid cleaning issues
    # ----------------------------------------------

    def test_rejects_non_list_cleaning_issues(self):

        with self.assertRaisesRegex(
            TypeError,
            "must be a list"
        ):
            self.save_dataset(cleaning_issues="invalid")

    def test_rejects_non_dictionary_cleaning_issue(self):

        with self.assertRaisesRegex(
            TypeError,
            "Every cleaning issue"
        ):
            self.save_dataset(
                cleaning_issues=["invalid"]
            )

    # ----------------------------------------------
    # 7. Validate record counts
    # ----------------------------------------------

    def test_rejects_accepted_record_count_mismatch(self):

        metadata = dict(self.checkpoint_metadata)
        metadata["accepted_record_count"] = 3

        with self.assertRaisesRegex(
            ValueError,
            "does not match"
        ):
            self.save_dataset(checkpoint_metadata=metadata)

    def test_rejects_source_record_number_count_mismatch(self):

        metadata = dict(self.checkpoint_metadata)
        metadata["source_record_numbers"] = [1]

        with self.assertRaisesRegex(
            ValueError,
            "must match"
        ):
            self.save_dataset(checkpoint_metadata=metadata)

    # ----------------------------------------------
    # 8. Validate source record numbers
    # ----------------------------------------------

    def test_rejects_invalid_source_record_numbers(self):

        test_cases = [
            ([1, True], TypeError, "integers"),
            ([1, 0], ValueError, "positive"),
            ([1, 1], ValueError, "unique"),
            ([1, 4], ValueError, "exceeds")
        ]

        for numbers, error_type, message in test_cases:

            with self.subTest(numbers=numbers):

                metadata = dict(self.checkpoint_metadata)
                metadata["source_record_numbers"] = numbers

                with self.assertRaisesRegex(error_type, message):
                    self.save_dataset(checkpoint_metadata=metadata)

    # ----------------------------------------------
    # 9. Confirm accepted checkpoint exists
    # ----------------------------------------------

    def test_rejects_missing_accepted_checkpoint(self):

        missing_path = self.root / "missing_checkpoint.json"

        with self.assertRaises(FileNotFoundError):

            self.save_dataset(
                accepted_checkpoint_path=missing_path
            )










class TestSaveQualityReport(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)
        self.output_dir = self.root / "reports"

        self.logger = Mock(spec=logging.Logger)

        self.report = {
            "report_metadata": {
                "report_type": "unified_data_quality_report",
                "report_version": "1.0"
            },
            "pipeline_metadata": {
                "source_url": "https://dummyjson.com/products",
                "raw_snapshot_file": "products_test.json",
                "accepted_checkpoint_file": "accepted_products_test.json",
                "cleaned_dataset_file": "cleaned_products_test.json"
            },
            "validation": {
                "summary": {
                    "total_records": 2,
                    "accepted_records": 2,
                    "rejected_records": 0,
                    "warning_count": 0,
                    "error_count": 0
                },
                "issues": []
            },
            "cleaning": {
                "summary": {
                    "input_records": 2,
                    "cleaned_records": 2,
                    "total_issues": 1,
                    "issues_by_severity": {
                        "error": 0,
                        "warning": 1
                    }
                },
                "issues": [
                    {
                        "severity": "WARNING",
                        "field": "brand",
                        "action": "normalized_missing_optional_text_to_none"
                    }
                ]
            },
            "data_quality": {
                "summary": {
                    "total_products": 2,
                    "total_checks": 7,
                    "passed_checks": 7,
                    "failed_checks": 0,
                    "total_issues": 0,
                    "issues_by_severity": {
                        "error": 0,
                        "warning": 0
                    }
                },
                "metrics": {
                    "missing_values": {
                        "brand": 1
                    },
                    "duplicate_product_ids": 0
                },
                "checks": [
                    {
                        "check_id": "required_fields_completeness",
                        "status": "passed"
                    }
                ],
                "issues": []
            }
        }

    def save_report(self, **overrides):

        arguments = {
            "report": self.report,
            "logger": self.logger,
            "output_dir": self.output_dir
        }

        arguments.update(overrides)

        return save_quality_report(**arguments)

    # ----------------------------------------------
    # 1. Save unified report and metadata
    # ----------------------------------------------

    def test_saves_unified_report_and_metadata(self):

        output_path = self.save_report()

        self.assertTrue(output_path.is_file())
        self.assertEqual(output_path.parent, self.output_dir)
        self.assertEqual(output_path.suffix, ".json")

        with output_path.open("r", encoding="utf-8") as file:
            saved_report = json.load(file)

        self.assertEqual(
            saved_report["report_metadata"]["report_type"],
            "unified_data_quality_report"
        )

        self.assertEqual(
            saved_report["report_metadata"]["report_version"],
            "1.0"
        )

        generated_at = saved_report["report_metadata"]["generated_at_utc"]

        self.assertIsInstance(generated_at, str)
        self.assertTrue(generated_at.endswith("Z"))

    # ----------------------------------------------
    # 2. Preserve all report sections and content
    # ----------------------------------------------

    def test_preserves_all_report_sections(self):

        output_path = self.save_report()

        with output_path.open("r", encoding="utf-8") as file:
            saved_report = json.load(file)

        for section in (
            "pipeline_metadata",
            "validation",
            "cleaning",
            "data_quality"
        ):
            self.assertIn(section, saved_report)

        self.assertEqual(
            saved_report["validation"],
            self.report["validation"]
        )

        self.assertEqual(
            saved_report["cleaning"],
            self.report["cleaning"]
        )

        self.assertEqual(
            saved_report["data_quality"],
            self.report["data_quality"]
        )

    # ----------------------------------------------
    # 3. Preserve Unicode and nested structures
    # ----------------------------------------------

    def test_preserves_unicode_and_nested_data(self):

        report = deepcopy(self.report)

        report["cleaning"]["issues"][0]["message"] = (
            "تم توحيد القيمة المفقودة."
        )

        output_path = self.save_report(report=report)

        with output_path.open("r", encoding="utf-8") as file:
            saved_report = json.load(file)

        self.assertEqual(
            saved_report["cleaning"]["issues"][0]["message"],
            "تم توحيد القيمة المفقودة."
        )

        self.assertEqual(
            saved_report["data_quality"]["metrics"]["missing_values"]["brand"],
            1
        )

    # ----------------------------------------------
    # 4. Create output directory
    # ----------------------------------------------

    def test_creates_output_directory(self):

        self.assertFalse(self.output_dir.exists())

        output_path = self.save_report()

        self.assertTrue(self.output_dir.is_dir())
        self.assertTrue(output_path.is_file())

    # ----------------------------------------------
    # 5. Support a custom output directory
    # ----------------------------------------------

    def test_saves_report_to_custom_output_directory(self):

        custom_output_dir = self.root / "custom_reports"

        output_path = self.save_report(
            output_dir=custom_output_dir
        )

        self.assertEqual(output_path.parent, custom_output_dir)
        self.assertTrue(output_path.is_file())

    # ----------------------------------------------
    # 6. Preserve the original report
    # ----------------------------------------------

    def test_does_not_modify_original_report(self):

        original_report = deepcopy(self.report)

        self.save_report()

        self.assertEqual(self.report, original_report)

        self.assertNotIn(
            "generated_at_utc",
            self.report["report_metadata"]
        )

    # ----------------------------------------------
    # 7. Reject invalid report input
    # ----------------------------------------------

    def test_rejects_non_dictionary_report(self):

        with self.assertRaisesRegex(
            TypeError,
            "must be a dictionary"
        ):

            self.save_report(report="invalid")

    # ----------------------------------------------
    # 8. Validate report metadata
    # ----------------------------------------------

    def test_rejects_missing_report_metadata(self):

        invalid_report = {
            "pipeline_metadata": {}
        }

        with self.assertRaisesRegex(
            ValueError,
            "Report metadata"
        ):

            self.save_report(report=invalid_report)

    def test_rejects_non_dictionary_report_metadata(self):

        invalid_report = {
            "report_metadata": "invalid"
        }

        with self.assertRaisesRegex(
            ValueError,
            "Report metadata"
        ):

            self.save_report(report=invalid_report)

    # ----------------------------------------------
    # 9. Log successful report creation
    # ----------------------------------------------

    def test_logs_successful_report_creation(self):

        self.save_report()

        self.logger.info.assert_called_once()













if __name__ == "__main__":
    unittest.main(verbosity=2)
