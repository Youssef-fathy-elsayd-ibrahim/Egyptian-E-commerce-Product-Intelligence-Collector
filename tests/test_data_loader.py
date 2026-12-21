
# I made ChatGPT Generate this test_data_loader.py for me to test my code
# To test this run:
# python -m unittest tests.test_data_loader -v
"""إحنا كده بنختبر:
1. قراءة JSON صحيح.
2. الحفاظ على الـNested Data والنصوص العربية.
3. التعامل مع ملف غير موجود.
4. التعامل مع JSON غير صالح.
5. فحص Snapshot سليمة.
6. التعامل مع Root structure غير متوقعة أثناء الفحص.

test_loads_valid_json_snapshot: يختبر قراءة JSON صالح.
test_preserves_nested_data_and_unicode: يختبر الحفاظ على الـNested Data والنصوص العربية.
test_missing_file_raises_file_not_found_error: يختبر التعامل مع الملف غير الموجود.
test_invalid_json_raises_decode_error: يختبر JSON غير صالح.
test_inspects_valid_snapshot: يختبر تسجيل معلومات Snapshot صحيحة.
test_inspects_unexpected_root_type: يختبر التعامل مع Root Type غير متوقعة.

"""


import json
import logging
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from src.data_loader import (
    load_raw_snapshot,
    inspect_raw_snapshot,
    load_accepted_checkpoint,
    load_cleaned_dataset
)


class TestLoadRawSnapshot(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.file_path = (
            Path(self.temp_dir.name) / "test_snapshot.json"
        )

        self.logger = Mock(spec=logging.Logger)

        self.expected_snapshot = {
            "metadata": {
                "source_url": "https://dummyjson.com/products",
                "record_count": 1
            },
            "products": [
                {
                    "id": 1,
                    "title": "Test Product",
                    "description": "منتج تجريبي",
                    "price": 100,
                    "dimensions": {
                        "width": 10,
                        "height": 20,
                        "depth": 30
                    }
                }
            ]
        }

    # ----------------------------------------------
    # 1. Load a valid JSON snapshot
    # ----------------------------------------------

    def test_loads_valid_json_snapshot(self):

        with self.file_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                self.expected_snapshot,
                file,
                ensure_ascii=False,
                indent=4
            )

        result = load_raw_snapshot(
            file_path=self.file_path,
            logger=self.logger
        )

        self.assertEqual(
            result,
            self.expected_snapshot
        )

        self.logger.info.assert_called()

    # ----------------------------------------------
    # 2. Preserve nested data and Unicode text
    # ----------------------------------------------

    def test_preserves_nested_data_and_unicode(self):

        with self.file_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                self.expected_snapshot,
                file,
                ensure_ascii=False
            )

        result = load_raw_snapshot(
            file_path=self.file_path,
            logger=self.logger
        )

        self.assertEqual(
            result["products"][0]["description"],
            "منتج تجريبي"
        )

        self.assertEqual(
            result["products"][0]["dimensions"]["width"],
            10
        )

    # ----------------------------------------------
    # 3. File does not exist
    # ----------------------------------------------

    def test_missing_file_raises_file_not_found_error(self):

        missing_path = (
            Path(self.temp_dir.name) / "missing.json"
        )

        with self.assertRaises(FileNotFoundError):
            load_raw_snapshot(
                file_path=missing_path,
                logger=self.logger
            )

        self.logger.exception.assert_called_once()

    # ----------------------------------------------
    # 4. Invalid JSON content
    # ----------------------------------------------

    def test_invalid_json_raises_decode_error(self):

        self.file_path.write_text(
            '{"metadata": {"record_count": 1}',
            encoding="utf-8"
        )

        with self.assertRaises(json.JSONDecodeError):
            load_raw_snapshot(
                file_path=self.file_path,
                logger=self.logger
            )

        self.logger.exception.assert_called_once()


class TestInspectRawSnapshot(unittest.TestCase):

    def setUp(self):
        self.logger = Mock(spec=logging.Logger)

        self.snapshot = {
            "metadata": {
                "record_count": 1
            },
            "products": [
                {
                    "id": 1,
                    "title": "Test Product",
                    "price": 100
                }
            ]
        }

    # ----------------------------------------------
    # 5. Inspect a valid snapshot structure
    # ----------------------------------------------

    def test_inspects_valid_snapshot(self):

        inspect_raw_snapshot(
            snapshot=self.snapshot,
            logger=self.logger
        )

        self.logger.info.assert_any_call(
            "Snapshot root type: %s",
            "dict"
        )

        self.logger.info.assert_any_call(
            "Product records count found in this snapshot: %s",
            1
        )

    # ----------------------------------------------
    # 6. Unexpected root type does not crash inspection
    # ----------------------------------------------

    def test_inspects_unexpected_root_type(self):

        inspect_raw_snapshot(
            snapshot=[],
            logger=self.logger
        )

        self.logger.warning.assert_called_once()




class TestLoadAcceptedCheckpoint(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.file_path = (
            Path(self.temp_dir.name) / "accepted_products_test.json"
        )

        self.logger = Mock(spec=logging.Logger)

        self.checkpoint = {
            "metadata": {
                "source_url": "https://dummyjson.com/products",
                "raw_snapshot_file": "products_test.json",
                "raw_collected_at_utc": "2026-12-07T20:00:00Z",
                "checkpoint_created_at_utc": "2026-12-07T20:01:00Z",
                "raw_record_count": 3,
                "accepted_record_count": 2,
                "source_record_numbers": [1, 3],
                "validation_rules_version": "1.0"
            },
            "products": [
                {"id": 101, "title": "Samsung Phone"},
                {"id": 103, "title": "Apple Tablet"}
            ]
        }

    def write_checkpoint(self, checkpoint):
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(checkpoint, file)

    def test_loads_valid_accepted_checkpoint(self):

        self.write_checkpoint(self.checkpoint)

        result = load_accepted_checkpoint(
            file_path=self.file_path,
            logger=self.logger
        )

        self.assertEqual(result, self.checkpoint)

        self.assertEqual(
            [product["id"] for product in result["products"]],
            [101, 103]
        )

        self.assertEqual(
            result["metadata"]["source_record_numbers"],
            [1, 3]
        )

    def test_rejects_non_dictionary_root(self):

        self.write_checkpoint([])

        with self.assertRaisesRegex(
            ValueError,
            "root must be a dictionary"
        ):
            load_accepted_checkpoint(self.file_path, self.logger)

    def test_rejects_invalid_metadata(self):

        checkpoint = self.checkpoint.copy()
        checkpoint["metadata"] = None

        self.write_checkpoint(checkpoint)

        with self.assertRaisesRegex(
            ValueError,
            "metadata must be a dictionary"
        ):
            load_accepted_checkpoint(self.file_path, self.logger)

    def test_rejects_non_list_products(self):

        checkpoint = self.checkpoint.copy()
        checkpoint["products"] = {}

        self.write_checkpoint(checkpoint)

        with self.assertRaisesRegex(
            ValueError,
            "products must be a list"
        ):
            load_accepted_checkpoint(self.file_path, self.logger)

    def test_rejects_non_dictionary_product(self):

        checkpoint = self.checkpoint.copy()
        checkpoint["products"] = [
            {"id": 101},
            None
        ]

        self.write_checkpoint(checkpoint)

        with self.assertRaisesRegex(
            ValueError,
            "Every accepted product must be a dictionary"
        ):
            load_accepted_checkpoint(self.file_path, self.logger)

    def test_rejects_accepted_record_count_mismatch(self):

        checkpoint = self.checkpoint.copy()
        checkpoint["metadata"] = {
            **self.checkpoint["metadata"],
            "accepted_record_count": 5
        }

        self.write_checkpoint(checkpoint)

        with self.assertRaisesRegex(
            ValueError,
            "does not match the product collection"
        ):
            load_accepted_checkpoint(self.file_path, self.logger)

    def test_rejects_source_record_number_count_mismatch(self):

        checkpoint = self.checkpoint.copy()
        checkpoint["metadata"] = {
            **self.checkpoint["metadata"],
            "source_record_numbers": [1]
        }

        self.write_checkpoint(checkpoint)

        with self.assertRaisesRegex(
            ValueError,
            "must match the number of products"
        ):
            load_accepted_checkpoint(self.file_path, self.logger)

    def test_rejects_invalid_source_record_numbers(self):

        invalid_values = [
            [1, "3"],
            [1, 0],
            [1, -3],
            [1, True]
        ]

        for numbers in invalid_values:

            with self.subTest(numbers=numbers):

                checkpoint = self.checkpoint.copy()
                checkpoint["metadata"] = {
                    **self.checkpoint["metadata"],
                    "source_record_numbers": numbers
                }

                self.write_checkpoint(checkpoint)

                with self.assertRaisesRegex(
                    ValueError,
                    "positive integers"
                ):
                    load_accepted_checkpoint(
                        self.file_path,
                        self.logger
                    )

    def test_rejects_duplicate_source_record_numbers(self):

        checkpoint = self.checkpoint.copy()
        checkpoint["metadata"] = {
            **self.checkpoint["metadata"],
            "source_record_numbers": [1, 1]
        }

        self.write_checkpoint(checkpoint)

        with self.assertRaisesRegex(
            ValueError,
            "must be unique"
        ):
            load_accepted_checkpoint(self.file_path, self.logger)

    def test_rejects_source_record_number_exceeding_raw_count(self):

        checkpoint = self.checkpoint.copy()
        checkpoint["metadata"] = {
            **self.checkpoint["metadata"],
            "source_record_numbers": [1, 4]
        }

        self.write_checkpoint(checkpoint)

        with self.assertRaisesRegex(
            ValueError,
            "exceeds the raw snapshot record count"
        ):
            load_accepted_checkpoint(self.file_path, self.logger)




class TestLoadCleanedDataset(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.file_path = (
            Path(self.temp_dir.name) / "cleaned_products_test.json"
        )

        self.logger = Mock(spec=logging.Logger)

        self.cleaned_dataset = {
            "metadata": {
                "source_url": "https://dummyjson.com/products",
                "raw_snapshot_file": "products_test.json",
                "accepted_checkpoint_file": "accepted_products_test.json",
                "raw_collected_at_utc": "2026-12-07T20:00:00Z",
                "checkpoint_created_at_utc": "2026-12-07T20:01:00Z",
                "cleaned_at_utc": "2026-12-07T20:02:00Z",
                "raw_record_count": 3,
                "accepted_record_count": 2,
                "cleaned_record_count": 2,
                "cleaning_issue_count": 1,
                "source_record_numbers": [1, 3],
                "validation_rules_version": "1.0",
                "cleaning_rules_version": "1.0"
            },
            "products": [
                {
                    "id": 101,
                    "title": "Samsung Phone",
                    "brand": None,
                    "tags": ["phone", "electronics"],
                    "reviews": [
                        {"rating": 5, "comment": "منتج ممتاز"}
                    ]
                },
                {
                    "id": 103,
                    "title": "Apple Tablet",
                    "brand": "Apple",
                    "tags": ["tablet"]
                }
            ]
        }

    def write_dataset(self, dataset):
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(dataset, file, ensure_ascii=False, indent=4)

    def test_loads_valid_cleaned_dataset(self):
        self.write_dataset(self.cleaned_dataset)

        result = load_cleaned_dataset(
            file_path=self.file_path,
            logger=self.logger
        )

        self.assertEqual(result, self.cleaned_dataset)
        self.assertEqual(len(result["products"]), 2)
        self.assertEqual(
            result["metadata"]["source_record_numbers"],
            [1, 3]
        )

    def test_preserves_nested_data_and_unicode(self):
        self.write_dataset(self.cleaned_dataset)

        result = load_cleaned_dataset(
            file_path=self.file_path,
            logger=self.logger
        )

        self.assertEqual(
            result["products"][0]["reviews"][0]["comment"],
            "منتج ممتاز"
        )

        self.assertEqual(
            result["products"][0]["tags"],
            ["phone", "electronics"]
        )

    def test_rejects_non_dictionary_root(self):
        self.write_dataset([])

        with self.assertRaisesRegex(
            ValueError,
            "root must be a dictionary"
        ):
            load_cleaned_dataset(self.file_path, self.logger)

    def test_rejects_invalid_metadata(self):
        dataset = {
            **self.cleaned_dataset,
            "metadata": None
        }
        self.write_dataset(dataset)

        with self.assertRaisesRegex(
            ValueError,
            "metadata must be a dictionary"
        ):
            load_cleaned_dataset(self.file_path, self.logger)

    def test_rejects_non_list_products(self):
        dataset = {
            **self.cleaned_dataset,
            "products": {}
        }
        self.write_dataset(dataset)

        with self.assertRaisesRegex(
            ValueError,
            "products must be a list"
        ):
            load_cleaned_dataset(self.file_path, self.logger)

    def test_rejects_non_dictionary_product(self):
        dataset = {
            **self.cleaned_dataset,
            "products": [
                {"id": 101},
                None
            ]
        }
        self.write_dataset(dataset)

        with self.assertRaisesRegex(
            ValueError,
            "Every cleaned product must be a dictionary"
        ):
            load_cleaned_dataset(self.file_path, self.logger)

    def test_rejects_cleaned_record_count_mismatch(self):
        dataset = {
            **self.cleaned_dataset,
            "metadata": {
                **self.cleaned_dataset["metadata"],
                "cleaned_record_count": 5
            }
        }
        self.write_dataset(dataset)

        with self.assertRaisesRegex(
            ValueError,
            "does not match the product collection"
        ):
            load_cleaned_dataset(self.file_path, self.logger)

    def test_rejects_accepted_cleaned_count_mismatch(self):
        dataset = {
            **self.cleaned_dataset,
            "metadata": {
                **self.cleaned_dataset["metadata"],
                "accepted_record_count": 1
            }
        }
        self.write_dataset(dataset)

        with self.assertRaisesRegex(
            ValueError,
            "Accepted record count does not match the cleaned record count"
        ):
            load_cleaned_dataset(self.file_path, self.logger)

    def test_rejects_invalid_source_record_numbers(self):
        invalid_values = [
            [1, "3"],
            [1, 0],
            [1, -3],
            [1, True]
        ]

        for numbers in invalid_values:
            with self.subTest(numbers=numbers):
                dataset = {
                    **self.cleaned_dataset,
                    "metadata": {
                        **self.cleaned_dataset["metadata"],
                        "source_record_numbers": numbers
                    }
                }
                self.write_dataset(dataset)

                with self.assertRaisesRegex(
                    ValueError,
                    "positive integers"
                ):
                    load_cleaned_dataset(
                        self.file_path,
                        self.logger
                    )

    def test_rejects_duplicate_source_record_numbers(self):
        dataset = {
            **self.cleaned_dataset,
            "metadata": {
                **self.cleaned_dataset["metadata"],
                "source_record_numbers": [1, 1]
            }
        }
        self.write_dataset(dataset)

        with self.assertRaisesRegex(
            ValueError,
            "must be unique"
        ):
            load_cleaned_dataset(self.file_path, self.logger)

    def test_rejects_source_record_number_exceeding_raw_count(self):
        dataset = {
            **self.cleaned_dataset,
            "metadata": {
                **self.cleaned_dataset["metadata"],
                "source_record_numbers": [1, 4]
            }
        }
        self.write_dataset(dataset)

        with self.assertRaisesRegex(
            ValueError,
            "exceeds the raw snapshot record count"
        ):
            load_cleaned_dataset(self.file_path, self.logger)

    def test_rejects_source_record_number_count_mismatch(self):
        dataset = {
            **self.cleaned_dataset,
            "metadata": {
                **self.cleaned_dataset["metadata"],
                "source_record_numbers": [1]
            }
        }
        self.write_dataset(dataset)

        with self.assertRaisesRegex(
            ValueError,
            "must match the number of cleaned products"
        ):
            load_cleaned_dataset(self.file_path, self.logger)





if __name__ == "__main__":
    unittest.main(verbosity=2)
