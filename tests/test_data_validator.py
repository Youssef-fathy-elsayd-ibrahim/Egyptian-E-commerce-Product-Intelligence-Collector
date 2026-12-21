
"""
#	Test	الهدف
1	Valid snapshot	قبول Snapshot سليمة
2	Non-dictionary snapshot	رفض Root غير صحيح
3	Missing metadata	التحقق من وجود Metadata
4	Invalid source URL	التحقق من رابط المصدر
5	Invalid collection timestamp	التحقق من وقت الجمع
6	Record count mismatch	مطابقة العدد المعلن مع العدد الفعلي
7	Products not list	التحقق من نوع الـProducts
8	Non-dictionary product	عزل سجل ليس Dictionary
9	Missing title	رفض سجل يفتقد اسم المنتج
10	Negative price	رفض سعر غير صالح
11	Duplicate product ID	قبول الأول ورفض المكرر
12	Missing brand	عدم رفض منتج بسبب Brand اختياري
13	Invalid rating	إصدار Warning دون رفض
14	Stock/status mismatch	اكتشاف عدم الاتساق
15	Invalid dimensions	اكتشاف بُعد غير صالح
16	Invalid review rating	فحص البيانات المتداخلة
17	Empty products	قبول قائمة منتجات فارغة مع Metadata متسقة
"""

import logging
import unittest
from unittest.mock import Mock

from src.data_validator import validate_snapshot


class TestDataValidator(unittest.TestCase):

    def setUp(self):
        self.logger = Mock(spec=logging.Logger)

    @staticmethod
    def make_product():
        return {
        "id": 1,
        "title": "Test Product",
        "category": "electronics",
        "price": 100,
        "stock": 10,
        "availabilityStatus": "In Stock"
    }

    def make_snapshot(self, products=None):

        if products is None:
            products = [self.make_product()]

        return {
            "metadata": {
                "source_url": "https://dummyjson.com/products",
                "collected_at_utc": "2026-12-01T13:00:00.000000Z",
                "record_count": len(products)
            },
            "products": products
        }

    # ----------------------------------------------
    # 1. Valid snapshot
    # ----------------------------------------------

    def test_valid_snapshot_accepts_all_products(self):

        snapshot = self.make_snapshot()

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["total_records"],
            1
        )

        self.assertEqual(
            report["summary"]["accepted_records"],
            1
        )

        self.assertEqual(
            report["summary"]["rejected_records"],
            0
        )

    # ----------------------------------------------
    # 2. Invalid snapshot root
    # ----------------------------------------------

    def test_non_dictionary_snapshot_raises_error(self):

        with self.assertRaises(ValueError):
            validate_snapshot(
                snapshot=[],
                logger=self.logger
            )

    # ----------------------------------------------
    # 3. Missing metadata
    # ----------------------------------------------

    def test_missing_metadata_raises_error(self):

        snapshot = self.make_snapshot()
        snapshot.pop("metadata")

        with self.assertRaises(ValueError):
            validate_snapshot(
                snapshot=snapshot,
                logger=self.logger
            )

    # ----------------------------------------------
    # 4. Invalid source URL
    # ----------------------------------------------

    def test_invalid_source_url_raises_error(self):

        snapshot = self.make_snapshot()
        snapshot["metadata"]["source_url"] = (
            "http://example.com/products"
        )

        with self.assertRaises(ValueError):
            validate_snapshot(
                snapshot=snapshot,
                logger=self.logger
            )

    # ----------------------------------------------
    # 5. Invalid collection timestamp
    # ----------------------------------------------

    def test_invalid_collection_timestamp_raises_error(self):

        snapshot = self.make_snapshot()

        snapshot["metadata"]["collected_at_utc"] = (
            "2026-12-01 13:00:00"
        )

        with self.assertRaises(ValueError):
            validate_snapshot(
                snapshot=snapshot,
                logger=self.logger
            )

    # ----------------------------------------------
    # 6. Record count mismatch
    # ----------------------------------------------

    def test_record_count_mismatch_raises_error(self):

        snapshot = self.make_snapshot()
        snapshot["metadata"]["record_count"] = 10

        with self.assertRaises(ValueError):
            validate_snapshot(
                snapshot=snapshot,
                logger=self.logger
            )

    # ----------------------------------------------
    # 7. Products must be a list
    # ----------------------------------------------

    def test_products_not_list_raises_error(self):

        snapshot = self.make_snapshot()
        snapshot["products"] = "not a list"

        with self.assertRaises(ValueError):
            validate_snapshot(
                snapshot=snapshot,
                logger=self.logger
            )

    # ----------------------------------------------
    # 8. Product record is not a dictionary
    # ----------------------------------------------

    def test_non_dictionary_product_is_rejected(self):

        snapshot = self.make_snapshot(products=[None])

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["accepted_records"],
            0
        )

        self.assertEqual(
            report["summary"]["rejected_records"],
            1
        )

        self.assertEqual(
            report["issues"][0]["field"],
            "product"
        )

    # ----------------------------------------------
    # 9. Missing required title
    # ----------------------------------------------

    def test_missing_title_rejects_product(self):

        product = self.make_product()
        product.pop("title")

        snapshot = self.make_snapshot(products=[product])

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["rejected_records"],
            1
        )

        self.assertEqual(
            report["issues"][0]["field"],
            "title"
        )

    # ----------------------------------------------
    # 10. Negative product price
    # ----------------------------------------------

    def test_negative_price_rejects_product(self):

        product = self.make_product()
        product["price"] = -50

        snapshot = self.make_snapshot(products=[product])

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["rejected_records"],
            1
        )

        self.assertEqual(
            report["issues"][0]["severity"],
            "ERROR"
        )

    # ----------------------------------------------
    # 11. Duplicate product IDs
    # ----------------------------------------------

    def test_duplicate_product_id_rejects_duplicate_record(self):

        first_product = self.make_product()

        second_product = self.make_product()
        second_product["title"] = "Another Product"

        snapshot = self.make_snapshot(
            products=[first_product, second_product]
        )

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["accepted_records"],
            1
        )

        self.assertEqual(
            report["summary"]["rejected_records"],
            1
        )

        self.assertEqual(
            report["rejected_records"][0]["record_number"],
            2
        )

    # ----------------------------------------------
    # 12. Missing optional brand
    # ----------------------------------------------

    def test_missing_brand_does_not_reject_product(self):

        product = self.make_product()

        snapshot = self.make_snapshot(products=[product])

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["accepted_records"],
            1
        )

        self.assertEqual(
            report["summary"]["rejected_records"],
            0
        )

    # ----------------------------------------------
    # 13. Invalid rating produces a warning
    # ----------------------------------------------

    def test_invalid_rating_produces_warning(self):

        product = self.make_product()
        product["rating"] = 6

        snapshot = self.make_snapshot(products=[product])

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["accepted_records"],
            1
        )

        self.assertEqual(
            report["summary"]["warning_count"],
            1
        )

        self.assertEqual(
            report["issues"][0]["severity"],
            "WARNING"
        )

    # ----------------------------------------------
    # 14. Stock and availability mismatch
    # ----------------------------------------------

    def test_stock_status_mismatch_produces_warning(self):

        product = self.make_product()
        product["stock"] = 0
        product["availabilityStatus"] = "In Stock"

        snapshot = self.make_snapshot(products=[product])

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["accepted_records"],
            1
        )

        self.assertEqual(
            report["summary"]["warning_count"],
            1
        )

    # ----------------------------------------------
    # 15. Invalid dimensions produce warnings
    # ----------------------------------------------

    def test_invalid_dimensions_produce_warning(self):

        product = self.make_product()
        product["dimensions"] = {
            "width": 0,
            "height": 10,
            "depth": 20
        }

        snapshot = self.make_snapshot(products=[product])

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["accepted_records"],
            1
        )

        self.assertEqual(
            report["summary"]["warning_count"],
            1
        )

        self.assertEqual(
            report["issues"][0]["field"],
            "dimensions.width"
        )

    # ----------------------------------------------
    # 16. Invalid nested review produces a warning
    # ----------------------------------------------

    def test_invalid_review_rating_produces_warning(self):

        product = self.make_product()
        product["reviews"] = [
            {
                "rating": 6,
                "comment": "Test review"
            }
        ]

        snapshot = self.make_snapshot(products=[product])

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["accepted_records"],
            1
        )

        self.assertEqual(
            report["summary"]["warning_count"],
            1
        )

    # ----------------------------------------------
    # 17. Empty products collection
    # ----------------------------------------------

    def test_empty_products_collection_is_valid(self):

        snapshot = self.make_snapshot(products=[])

        report = validate_snapshot(
            snapshot=snapshot,
            logger=self.logger
        )

        self.assertEqual(
            report["summary"]["total_records"],
            0
        )

        self.assertEqual(
            report["summary"]["accepted_records"],
            0
        )

        self.assertEqual(
            report["summary"]["rejected_records"],
            0
        )

    # ----------------------------------------------
    # 18. 
    # ----------------------------------------------

    def test_accepted_records_preserve_original_record_numbers(self):

        snapshot = {
            "metadata": {
                "source_url": "https://dummyjson.com/products",
                "collected_at_utc": "2026-12-04T00:00:00Z",
                "record_count": 3
            },
            "products": [
                {
                    "id": 101,
                    "title": "Samsung Phone",
                    "category": "smartphones",
                    "price": 500,
                    "availabilityStatus": "In Stock"
                },
                {
                    "id": 102,
                    "category": "tablets",
                    "price": 300,
                    "availabilityStatus": "In Stock"
                },
                {
                    "id": 103,
                    "title": "Apple Tablet",
                    "category": "tablets",
                    "price": 700,
                    "availabilityStatus": "In Stock"
                }
            ]
        }

        report = validate_snapshot(
            snapshot=snapshot,
            logger=logging.getLogger("test_data_validator")
        )

        self.assertEqual(
            [product["id"] for product in report["accepted_records"]],
            [101, 103]
        )

        self.assertEqual(
            report["accepted_record_numbers"],
            [1, 3]
        )

        self.assertEqual(
            report["rejected_records"][0]["record_number"],
            2
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
