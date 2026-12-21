
import csv
import json
import logging
import tempfile
import unittest
from pathlib import Path

from src.data_exporter import (
    PRODUCT_COLUMNS,
    REVIEW_COLUMNS,
    export_analysis_data,
)


class TestExportAnalysisData(unittest.TestCase):

    def setUp(self):
        self.logger = logging.getLogger("test_data_exporter")

        self.cleaned_dataset = {
            "metadata": {
                "raw_record_count": 1,
                "accepted_record_count": 1,
                "cleaned_record_count": 1,
            },
            "products": [
                {
                    "id": 101,
                    "title": "Laptop",
                    "description": "A powerful laptop",
                    "category": "laptops",
                    "price": 1500.0,
                    "discountPercentage": 10.0,
                    "rating": 4.5,
                    "stock": 20,
                    "tags": ["electronics", "computers"],
                    "brand": "Example Brand",
                    "sku": "LAP-101",
                    "weight": 2,
                    "dimensions": {
                        "width": 30.5,
                        "height": 20.2,
                        "depth": 2.1,
                    },
                    "warrantyInformation": "2 years",
                    "shippingInformation": "Ships in 2 days",
                    "availabilityStatus": "In Stock",
                    "reviews": [
                        {
                            "rating": 5,
                            "comment": "Excellent product",
                            "date": "2026-01-01T10:00:00Z",
                            "reviewerName": "Ahmed",
                            "reviewerEmail": "ahmed@example.com",
                        },
                        {
                            "rating": 4,
                            "comment": "Good product",
                            "date": "2026-01-02T10:00:00Z",
                            "reviewerName": "Sara",
                            "reviewerEmail": "sara@example.com",
                        },
                    ],
                    "returnPolicy": "30 days",
                    "minimumOrderQuantity": 1,
                    "meta": {
                        "barcode": "0123456789012",
                        "createdAt": "2025-01-01T00:00:00Z",
                        "updatedAt": "2026-01-01T00:00:00Z",
                        "qrCode": "https://example.com/qr/101",
                    },
                    "images": [
                        "https://example.com/image1.jpg",
                        "https://example.com/image2.jpg",
                    ],
                    "thumbnail": "https://example.com/thumbnail.jpg",
                }
            ],
        }

    def _export(self, cleaned_dataset=None, output_dir=None):
        if cleaned_dataset is None:
            cleaned_dataset = self.cleaned_dataset

        return export_analysis_data(
            cleaned_dataset=cleaned_dataset,
            logger=self.logger,
            output_dir=output_dir,
        )

    def _read_csv(self, file_path):
        with file_path.open(
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as csv_file:
            return list(csv.DictReader(csv_file))

    def test_creates_both_csv_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            self.assertTrue(paths["products"].is_file())
            self.assertTrue(paths["reviews"].is_file())

    def test_returns_expected_path_keys(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            self.assertEqual(
                set(paths.keys()),
                {"products", "reviews"}
            )

    def test_uses_same_timestamp_for_both_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            products_timestamp = (
                paths["products"].stem.removeprefix("products_")
            )

            reviews_timestamp = (
                paths["reviews"].stem.removeprefix("reviews_")
            )

            self.assertEqual(
                products_timestamp,
                reviews_timestamp
            )

    def test_products_csv_has_expected_columns(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            with paths["products"].open(
                encoding="utf-8-sig",
                newline=""
            ) as csv_file:
                reader = csv.DictReader(csv_file)

                self.assertEqual(
                    tuple(reader.fieldnames),
                    PRODUCT_COLUMNS
                )

    def test_reviews_csv_has_expected_columns(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            with paths["reviews"].open(
                encoding="utf-8-sig",
                newline=""
            ) as csv_file:
                reader = csv.DictReader(csv_file)

                self.assertEqual(
                    tuple(reader.fieldnames),
                    REVIEW_COLUMNS
                )

    def test_exports_one_row_per_product(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            products = self._read_csv(paths["products"])

            self.assertEqual(len(products), 1)
            self.assertEqual(products[0]["id"], "101")

    def test_flattens_dimensions_and_meta_fields(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            products = self._read_csv(paths["products"])
            product = products[0]

            self.assertEqual(
                product["dimension_width"],
                "30.5"
            )
            self.assertEqual(
                product["dimension_height"],
                "20.2"
            )
            self.assertEqual(
                product["dimension_depth"],
                "2.1"
            )
            self.assertEqual(
                product["barcode"],
                "0123456789012"
            )
            self.assertEqual(
                product["created_at"],
                "2025-01-01T00:00:00Z"
            )

    def test_serializes_list_fields_as_json(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            products = self._read_csv(paths["products"])
            product = products[0]

            self.assertEqual(
                json.loads(product["tags"]),
                ["electronics", "computers"]
            )

            self.assertEqual(
                json.loads(product["images"]),
                [
                    "https://example.com/image1.jpg",
                    "https://example.com/image2.jpg",
                ]
            )

    def test_exports_one_row_per_review(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            reviews = self._read_csv(paths["reviews"])

            self.assertEqual(len(reviews), 2)

    def test_reviews_are_linked_to_their_product(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(output_dir=Path(temp_dir))

            reviews = self._read_csv(paths["reviews"])

            self.assertEqual(
                {review["product_id"] for review in reviews},
                {"101"}
            )

            self.assertEqual(
                [review["review_index"] for review in reviews],
                ["1", "2"]
            )

    def test_preserves_unicode_text(self):
        dataset = {
            "products": [
                {
                    **self.cleaned_dataset["products"][0],
                    "title": "هاتف ذكي",
                    "reviews": [
                        {
                            "rating": 5,
                            "comment": "منتج ممتاز",
                            "date": "2026-01-01T10:00:00Z",
                            "reviewerName": "محمد",
                            "reviewerEmail": "mohamed@example.com",
                        }
                    ],
                }
            ]
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(
                cleaned_dataset=dataset,
                output_dir=Path(temp_dir)
            )

            products = self._read_csv(paths["products"])
            reviews = self._read_csv(paths["reviews"])

            self.assertEqual(products[0]["title"], "هاتف ذكي")
            self.assertEqual(reviews[0]["comment"], "منتج ممتاز")
            self.assertEqual(reviews[0]["reviewer_name"], "محمد")

    def test_handles_empty_products_list(self):
        dataset = {"products": []}

        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(
                cleaned_dataset=dataset,
                output_dir=Path(temp_dir)
            )

            self.assertEqual(
                self._read_csv(paths["products"]),
                []
            )

            self.assertEqual(
                self._read_csv(paths["reviews"]),
                []
            )

    def test_handles_products_without_reviews(self):
        dataset = {
            "products": [
                {
                    **self.cleaned_dataset["products"][0],
                    "reviews": [],
                }
            ]
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(
                cleaned_dataset=dataset,
                output_dir=Path(temp_dir)
            )

            self.assertEqual(
                len(self._read_csv(paths["products"])),
                1
            )

            self.assertEqual(
                self._read_csv(paths["reviews"]),
                []
            )

    def test_handles_none_dimensions_and_meta(self):
        dataset = {
            "products": [
                {
                    **self.cleaned_dataset["products"][0],
                    "dimensions": None,
                    "meta": None,
                }
            ]
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            paths = self._export(
                cleaned_dataset=dataset,
                output_dir=Path(temp_dir)
            )

            product = self._read_csv(paths["products"])[0]

            self.assertEqual(product["dimension_width"], "")
            self.assertEqual(product["dimension_height"], "")
            self.assertEqual(product["dimension_depth"], "")
            self.assertEqual(product["barcode"], "")

    def test_rejects_non_dictionary_dataset(self):
        with self.assertRaises(TypeError):
            self._export(cleaned_dataset=[])

    def test_rejects_missing_products_list(self):
        with self.assertRaises(ValueError):
            self._export(cleaned_dataset={"metadata": {}})

    def test_rejects_non_list_products(self):
        with self.assertRaises(ValueError):
            self._export(
                cleaned_dataset={"products": {}}
            )

    def test_rejects_non_dictionary_product(self):
        with self.assertRaises(TypeError):
            self._export(
                cleaned_dataset={"products": ["invalid"]}
            )

    def test_rejects_invalid_dimensions_type(self):
        dataset = {
            "products": [
                {
                    **self.cleaned_dataset["products"][0],
                    "dimensions": "invalid",
                }
            ]
        }

        with self.assertRaises(TypeError):
            self._export(cleaned_dataset=dataset)

    def test_rejects_invalid_reviews_type(self):
        dataset = {
            "products": [
                {
                    **self.cleaned_dataset["products"][0],
                    "reviews": {},
                }
            ]
        }

        with self.assertRaises(TypeError):
            self._export(cleaned_dataset=dataset)

    def test_rejects_non_dictionary_review(self):
        dataset = {
            "products": [
                {
                    **self.cleaned_dataset["products"][0],
                    "reviews": ["invalid"],
                }
            ]
        }

        with self.assertRaises(TypeError):
            self._export(cleaned_dataset=dataset)


if __name__ == "__main__":
    unittest.main()
