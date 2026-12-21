
import logging
import unittest

from src.data_quality import assess_data_quality


class TestDataQualityCompleteness(unittest.TestCase):

    def setUp(self):
        self.logger = logging.getLogger("test_data_quality")

        self.product = {
            "id": 1,
            "title": "Test Product",
            "description": "A test product",
            "category": "beauty",
            "price": 100.0,
            "discountPercentage": 10.0,
            "rating": 4.5,
            "stock": 20,
            "weight": 2,
            "minimumOrderQuantity": 1,
            "availabilityStatus": "In Stock",
            "brand": None,
            "tags": ["beauty", "skincare"],
            "sku": "TEST-001",
            "dimensions": {
                "width": 10.0,
                "height": 15.0,
                "depth": 5.0
            },
            "reviews": [
                {
                    "rating": 5,
                    "comment": "Excellent",
                    "date": "2025-04-30T09:41:02.053Z",
                    "reviewerName": "Test User",
                    "reviewerEmail": "test@example.com"
                }
            ],
            "meta": {
                "createdAt": "2025-10-09T14:47:01.588Z",
                "updatedAt": "2026-05-23T11:27:41.868Z",
                "barcode": "0123456789012",
                "qrCode": "https://example.com/qr.png"
            },
            "images": ["https://example.com/product.png"],
            "thumbnail": "https://example.com/thumbnail.png",
            "warrantyInformation": "1 year",
            "shippingInformation": "Ships in 2 days",
            "returnPolicy": "30 days"
        }

        self.dataset = {
            "metadata": {
                "raw_record_count": 1,
                "accepted_record_count": 1,
                "cleaned_record_count": 1,
                "source_record_numbers": [1]
            },
            "products": [self.product]
        }

    def get_check(self, report, check_id):
        return next(
            check
            for check in report["checks"]
            if check["check_id"] == check_id
        )

    def test_valid_required_fields_pass_completeness_check(self):
        report = assess_data_quality(self.dataset, self.logger)

        check = self.get_check(
            report,
            "required_fields_completeness"
        )

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["checked_records"], 1)
        self.assertEqual(check["failed_records"], 0)

    def test_missing_required_field_fails_completeness_check(self):
        dataset = {
            **self.dataset,
            "products": [
                {
                    **self.product,
                    "title": None
                }
            ]
        }

        report = assess_data_quality(dataset, self.logger)

        check = self.get_check(
            report,
            "required_fields_completeness"
        )

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["failed_records"], 1)

        self.assertEqual(
            report["metrics"]["missing_values"]["title"],
            1
        )

        matching_issues = [
            issue
            for issue in report["issues"]
            if issue["check_id"] == "required_fields_completeness"
            and issue["field"] == "title"
        ]

        self.assertEqual(len(matching_issues), 1)
        self.assertEqual(matching_issues[0]["severity"], "error")

    def test_optional_brand_none_does_not_fail_completeness(self):
        dataset = {
            **self.dataset,
            "products": [
                {
                    **self.product,
                    "brand": None
                }
            ]
        }

        report = assess_data_quality(dataset, self.logger)

        check = self.get_check(
            report,
            "required_fields_completeness"
        )

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["failed_records"], 0)

        self.assertEqual(
            report["metrics"]["missing_values"]["brand"],
            1
        )




    
    def test_valid_field_types_pass_data_type_check(self):
        report = assess_data_quality(self.dataset, self.logger)

        check = self.get_check(
            report,
            "expected_data_types"
        )

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["checked_records"], 1)
        self.assertEqual(check["failed_records"], 0)

    def test_invalid_field_types_fail_data_type_check(self):
        invalid_product = {
            **self.product,
            "id": True,
            "title": 123,
            "category": ["beauty"],
            "price": "100",
            "brand": 456,
            "tags": ["beauty", 123]
        }

        dataset = {
            **self.dataset,
            "products": [invalid_product]
        }

        report = assess_data_quality(dataset, self.logger)

        check = self.get_check(
            report,
            "expected_data_types"
        )

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["failed_records"], 1)

        type_issues = [
            issue
            for issue in report["issues"]
            if issue["check_id"] == "expected_data_types"
        ]

        self.assertEqual(len(type_issues), 6)

        issue_fields = {
            issue["field"]
            for issue in type_issues
        }

        self.assertEqual(
            issue_fields,
            {
                "id",
                "title",
                "category",
                "price",
                "brand",
                "tags[1]"
            }
        )

    def test_optional_brand_none_passes_data_type_check(self):
        dataset = {
            **self.dataset,
            "products": [
                {
                    **self.product,
                    "brand": None
                }
            ]
        }

        report = assess_data_quality(dataset, self.logger)

        check = self.get_check(
            report,
            "expected_data_types"
        )

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["failed_records"], 0)

    def test_boolean_is_not_accepted_as_numeric_price(self):
        dataset = {
            **self.dataset,
            "products": [
                {
                    **self.product,
                    "price": True
                }
            ]
        }

        report = assess_data_quality(dataset, self.logger)

        type_issues = [
            issue
            for issue in report["issues"]
            if issue["check_id"] == "expected_data_types"
            and issue["field"] == "price"
        ]

        self.assertEqual(len(type_issues), 1)



class TestDataQualityNestedTypes(unittest.TestCase):

    def setUp(self):
        self.logger = logging.getLogger("test_data_quality")

        self.product = {
            "id": 1,
            "title": "Test Product",
            "description": "A test product",
            "category": "beauty",
            "price": 100.0,
            "discountPercentage": 10.0,
            "rating": 4.5,
            "stock": 20,
            "weight": 2,
            "minimumOrderQuantity": 1,
            "availabilityStatus": "In Stock",
            "brand": None,
            "tags": ["beauty", "skincare"],
            "dimensions": {
                "width": 10.0,
                "height": 15.0,
                "depth": 5.0
            },
            "reviews": [
                {
                    "rating": 5,
                    "comment": "Excellent",
                    "date": "2025-04-30T09:41:02.053Z",
                    "reviewerName": "Test User",
                    "reviewerEmail": "test@example.com"
                }
            ],
            "meta": {
                "createdAt": "2025-10-09T14:47:01.588Z",
                "updatedAt": "2026-05-23T11:27:41.868Z",
                "barcode": "0123456789012",
                "qrCode": "https://example.com/qr.png"
            }
        }

        self.dataset = {
            "metadata": {
                "raw_record_count": 1,
                "accepted_record_count": 1,
                "cleaned_record_count": 1,
                "source_record_numbers": [1]
            },
            "products": [self.product]
        }

    def get_type_issues(self, report):
        return [
            issue
            for issue in report["issues"]
            if issue["check_id"] == "expected_data_types"
        ]

    def test_valid_nested_types_pass(self):
        report = assess_data_quality(
            self.dataset,
            self.logger
        )

        check = next(
            check
            for check in report["checks"]
            if check["check_id"] == "expected_data_types"
        )

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["failed_records"], 0)

    def test_dimensions_must_be_dictionary(self):
        product = {
            **self.product,
            "dimensions": ["10", "15", "5"]
        }

        dataset = {
            **self.dataset,
            "products": [product]
        }

        report = assess_data_quality(dataset, self.logger)

        fields = {
            issue["field"]
            for issue in self.get_type_issues(report)
        }

        self.assertIn("dimensions", fields)

    def test_dimension_values_must_be_numeric(self):
        product = {
            **self.product,
            "dimensions": {
                "width": "10",
                "height": 15.0,
                "depth": 5.0
            }
        }

        dataset = {
            **self.dataset,
            "products": [product]
        }

        report = assess_data_quality(dataset, self.logger)

        fields = {
            issue["field"]
            for issue in self.get_type_issues(report)
        }

        self.assertIn("dimensions.width", fields)

    def test_review_items_must_be_dictionaries(self):
        product = {
            **self.product,
            "reviews": ["Excellent"]
        }

        dataset = {
            **self.dataset,
            "products": [product]
        }

        report = assess_data_quality(dataset, self.logger)

        fields = {
            issue["field"]
            for issue in self.get_type_issues(report)
        }

        self.assertIn("reviews[0]", fields)

    def test_review_fields_must_have_expected_types(self):
        invalid_review = {
            "rating": True,
            "comment": 123,
            "date": "2025-04-30T09:41:02.053Z",
            "reviewerName": "Test User",
            "reviewerEmail": "test@example.com"
        }

        product = {
            **self.product,
            "reviews": [invalid_review]
        }

        dataset = {
            **self.dataset,
            "products": [product]
        }

        report = assess_data_quality(dataset, self.logger)

        fields = {
            issue["field"]
            for issue in self.get_type_issues(report)
        }

        self.assertIn("reviews[0].rating", fields)
        self.assertIn("reviews[0].comment", fields)

    def test_meta_must_be_dictionary(self):
        product = {
            **self.product,
            "meta": "invalid metadata"
        }

        dataset = {
            **self.dataset,
            "products": [product]
        }

        report = assess_data_quality(dataset, self.logger)

        fields = {
            issue["field"]
            for issue in self.get_type_issues(report)
        }

        self.assertIn("meta", fields)

    def test_meta_fields_must_be_strings(self):
        product = {
            **self.product,
            "meta": {
                "createdAt": "2025-10-09T14:47:01.588Z",
                "updatedAt": "2026-05-23T11:27:41.868Z",
                "barcode": 123456789,
                "qrCode": "https://example.com/qr.png"
            }
        }

        dataset = {
            **self.dataset,
            "products": [product]
        }

        report = assess_data_quality(dataset, self.logger)

        fields = {
            issue["field"]
            for issue in self.get_type_issues(report)
        }

        self.assertIn("meta.barcode", fields)




class TestDataQualityValueValidity(unittest.TestCase):

    def setUp(self):
        self.logger = logging.getLogger("test_data_quality")

        self.product = {
            "id": 1,
            "title": "Test Product",
            "category": "beauty",
            "price": 100.0,
            "discountPercentage": 10.0,
            "rating": 4.5,
            "stock": 20,
            "weight": 2,
            "minimumOrderQuantity": 1,
            "dimensions": {
                "width": 10.0,
                "height": 15.0,
                "depth": 5.0
            },
            "reviews": [
                {
                    "rating": 5,
                    "comment": "Excellent",
                    "date": "2025-04-30T09:41:02.053Z",
                    "reviewerName": "Test User",
                    "reviewerEmail": "test@example.com"
                }
            ],
            "meta": {
                "createdAt": "2025-10-09T14:47:01.588Z",
                "updatedAt": "2026-05-23T11:27:41.868Z",
                "barcode": "0123456789012",
                "qrCode": "https://example.com/qr.png"
            }
        }

        self.dataset = {
            "metadata": {
                "raw_record_count": 1,
                "accepted_record_count": 1,
                "cleaned_record_count": 1,
                "source_record_numbers": [1]
            },
            "products": [self.product]
        }

    def assess_product(self, product):
        dataset = {
            **self.dataset,
            "products": [product]
        }
        return assess_data_quality(dataset, self.logger)

    def get_validity_check(self, report):
        return next(
            check
            for check in report["checks"]
            if check["check_id"] == "value_validity"
        )

    def get_validity_issues(self, report):
        return [
            issue
            for issue in report["issues"]
            if issue["check_id"] == "value_validity"
        ]

    def test_valid_values_pass_value_validity_check(self):
        report = self.assess_product(self.product)

        check = self.get_validity_check(report)

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["checked_records"], 1)
        self.assertEqual(check["failed_records"], 0)
        self.assertEqual(self.get_validity_issues(report), [])

    def test_invalid_top_level_values_are_detected(self):

        invalid_values = {
            "id": 0,
            "price": -1,
            "discountPercentage": 101,
            "rating": 5.1,
            "stock": -1,
            "weight": -1,
            "minimumOrderQuantity": 0
        }

        for field, invalid_value in invalid_values.items():

            with self.subTest(field=field):

                product = {
                    **self.product,
                    field: invalid_value
                }

                report = self.assess_product(product)

                fields = {
                    issue["field"]
                    for issue in self.get_validity_issues(report)
                }

                self.assertIn(field, fields)

                check = self.get_validity_check(report)
                self.assertEqual(check["status"], "failed")
                self.assertEqual(check["failed_records"], 1)

    def test_zero_is_valid_for_price_discount_stock_and_weight(self):

        product = {
            **self.product,
            "price": 0,
            "discountPercentage": 0,
            "stock": 0,
            "weight": 0
        }

        report = self.assess_product(product)

        self.assertEqual(self.get_validity_issues(report), [])
        self.assertEqual(
            self.get_validity_check(report)["status"],
            "passed"
        )

    def test_discount_percentage_boundaries_are_valid(self):

        for value in (0, 100):

            with self.subTest(value=value):

                product = {
                    **self.product,
                    "discountPercentage": value
                }

                report = self.assess_product(product)

                fields = {
                    issue["field"]
                    for issue in self.get_validity_issues(report)
                }

                self.assertNotIn("discountPercentage", fields)

    def test_rating_boundaries_are_valid(self):

        for value in (0, 5):

            with self.subTest(value=value):

                product = {
                    **self.product,
                    "rating": value
                }

                report = self.assess_product(product)

                fields = {
                    issue["field"]
                    for issue in self.get_validity_issues(report)
                }

                self.assertNotIn("rating", fields)

    def test_non_finite_top_level_values_are_rejected(self):

        invalid_values = {
            "price": float("nan"),
            "discountPercentage": float("inf"),
            "rating": float("-inf")
        }

        for field, invalid_value in invalid_values.items():

            with self.subTest(field=field):

                product = {
                    **self.product,
                    field: invalid_value
                }

                report = self.assess_product(product)

                fields = {
                    issue["field"]
                    for issue in self.get_validity_issues(report)
                }

                self.assertIn(field, fields)

    def test_boolean_values_are_not_reported_as_validity_errors(self):

        product = {
            **self.product,
            "price": True
        }

        report = self.assess_product(product)

        validity_fields = {
            issue["field"]
            for issue in self.get_validity_issues(report)
        }

        type_fields = {
            issue["field"]
            for issue in report["issues"]
            if issue["check_id"] == "expected_data_types"
        }

        self.assertNotIn("price", validity_fields)
        self.assertIn("price", type_fields)

    def test_wrong_numeric_types_are_not_reported_as_validity_errors(self):

        product = {
            **self.product,
            "price": "100"
        }

        report = self.assess_product(product)

        validity_fields = {
            issue["field"]
            for issue in self.get_validity_issues(report)
        }

        type_fields = {
            issue["field"]
            for issue in report["issues"]
            if issue["check_id"] == "expected_data_types"
        }

        self.assertNotIn("price", validity_fields)
        self.assertIn("price", type_fields)

    def test_invalid_dimensions_are_detected(self):

        product = {
            **self.product,
            "dimensions": {
                "width": 0,
                "height": -5,
                "depth": float("inf")
            }
        }

        report = self.assess_product(product)

        fields = {
            issue["field"]
            for issue in self.get_validity_issues(report)
        }

        self.assertEqual(
            fields,
            {
                "dimensions.width",
                "dimensions.height",
                "dimensions.depth"
            }
        )

    def test_valid_positive_dimensions_pass(self):

        product = {
            **self.product,
            "dimensions": {
                "width": 0.01,
                "height": 15,
                "depth": 5.5
            }
        }

        report = self.assess_product(product)

        dimension_issues = [
            issue
            for issue in self.get_validity_issues(report)
            if issue["field"].startswith("dimensions.")
        ]

        self.assertEqual(dimension_issues, [])

    def test_invalid_review_ratings_are_detected(self):

        invalid_ratings = [0, 5.1, float("nan"), float("inf")]

        reviews = [
            {
                **self.product["reviews"][0],
                "rating": rating
            }
            for rating in invalid_ratings
        ]

        product = {
            **self.product,
            "reviews": reviews
        }

        report = self.assess_product(product)

        fields = {
            issue["field"]
            for issue in self.get_validity_issues(report)
        }

        self.assertEqual(
            fields,
            {
                "reviews[0].rating",
                "reviews[1].rating",
                "reviews[2].rating",
                "reviews[3].rating"
            }
        )

    def test_review_rating_boundaries_are_valid(self):

        reviews = [
            {
                **self.product["reviews"][0],
                "rating": 1
            },
            {
                **self.product["reviews"][0],
                "rating": 5
            }
        ]

        product = {
            **self.product,
            "reviews": reviews
        }

        report = self.assess_product(product)

        review_issues = [
            issue
            for issue in self.get_validity_issues(report)
            if issue["field"].startswith("reviews[")
        ]

        self.assertEqual(review_issues, [])

    def test_invalid_values_metric_counts_issues_by_field(self):

        product = {
            **self.product,
            "price": -10,
            "stock": -5,
            "dimensions": {
                "width": 0,
                "height": 15,
                "depth": 5
            }
        }

        report = self.assess_product(product)

        self.assertEqual(
            report["metrics"]["invalid_values"],
            {
                "price": 1,
                "stock": 1,
                "dimensions.width": 1
            }
        )

    def test_quality_issue_records_include_validity_failures(self):

        product = {
            **self.product,
            "price": -10
        }

        report = self.assess_product(product)

        self.assertEqual(
            report["metrics"]["products_with_quality_issues"],
            1
        )

        self.assertEqual(
            self.get_validity_check(report)["failed_records"],
            1
        )

    def test_validity_issues_are_not_counted_twice_as_type_issues(self):

        product = {
            **self.product,
            "price": -10
        }

        report = self.assess_product(product)

        matching_issues = [
            issue
            for issue in report["issues"]
            if issue["field"] == "price"
        ]

        self.assertEqual(len(matching_issues), 1)
        self.assertEqual(
            matching_issues[0]["check_id"],
            "value_validity"
        )





class TestDataQualityUniqueness(unittest.TestCase):

    def setUp(self):
        self.logger = logging.getLogger("test_data_quality")

        self.product = {
            "id": 1,
            "title": "Test Product",
            "category": "beauty",
            "price": 100.0,
            "discountPercentage": 10.0,
            "rating": 4.5,
            "stock": 20,
            "weight": 2,
            "minimumOrderQuantity": 1,
            "availabilityStatus": "In Stock",
            "brand": None,
            "tags": ["beauty", "skincare"],
            "dimensions": {
                "width": 10.0,
                "height": 15.0,
                "depth": 5.0
            },
            "reviews": [],
            "meta": {
                "createdAt": "2025-10-09T14:47:01.588Z",
                "updatedAt": "2026-05-23T11:27:41.868Z",
                "barcode": "0123456789012",
                "qrCode": "https://example.com/qr.png"
            }
        }

    def create_dataset(self, product_ids):
        products = [
            {
                **self.product,
                "id": product_id
            }
            for product_id in product_ids
        ]

        record_count = len(products)

        return {
            "metadata": {
                "raw_record_count": record_count,
                "accepted_record_count": record_count,
                "cleaned_record_count": record_count,
                "source_record_numbers": list(
                    range(1, record_count + 1)
                )
            },
            "products": products
        }

    def assess_ids(self, product_ids):
        dataset = self.create_dataset(product_ids)

        return assess_data_quality(
            dataset,
            self.logger
        )

    def get_uniqueness_check(self, report):
        return next(
            check
            for check in report["checks"]
            if check["check_id"] == "unique_product_ids"
        )

    def get_uniqueness_issues(self, report):
        return [
            issue
            for issue in report["issues"]
            if issue["check_id"] == "unique_product_ids"
        ]

    def test_unique_ids_pass_uniqueness_check(self):
        report = self.assess_ids([101, 102, 103])

        check = self.get_uniqueness_check(report)

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["checked_records"], 3)
        self.assertEqual(check["failed_records"], 0)

        self.assertEqual(
            report["metrics"]["duplicate_product_ids"],
            0
        )

        self.assertEqual(
            report["metrics"]["products_with_duplicate_ids"],
            0
        )

        self.assertEqual(
            self.get_uniqueness_issues(report),
            []
        )

    def test_id_duplicated_twice_fails_uniqueness_check(self):
        report = self.assess_ids([101, 101])

        check = self.get_uniqueness_check(report)
        issues = self.get_uniqueness_issues(report)

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["checked_records"], 2)
        self.assertEqual(check["failed_records"], 2)

        self.assertEqual(
            report["metrics"]["duplicate_product_ids"],
            1
        )

        self.assertEqual(
            report["metrics"]["products_with_duplicate_ids"],
            2
        )

        self.assertEqual(len(issues), 2)

        for issue in issues:
            self.assertEqual(issue["severity"], "error")
            self.assertEqual(issue["field"], "id")

    def test_id_duplicated_three_times_counts_all_affected_records(self):
        report = self.assess_ids([101, 101, 101])

        check = self.get_uniqueness_check(report)

        self.assertEqual(check["failed_records"], 3)

        self.assertEqual(
            report["metrics"]["duplicate_product_ids"],
            1
        )

        self.assertEqual(
            report["metrics"]["products_with_duplicate_ids"],
            3
        )

        self.assertEqual(
            len(self.get_uniqueness_issues(report)),
            3
        )

    def test_multiple_duplicate_groups_are_counted_correctly(self):
        report = self.assess_ids([
            101,
            101,
            202,
            202,
            202,
            303
        ])

        check = self.get_uniqueness_check(report)

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["checked_records"], 6)
        self.assertEqual(check["failed_records"], 5)

        self.assertEqual(
            report["metrics"]["duplicate_product_ids"],
            2
        )

        self.assertEqual(
            report["metrics"]["products_with_duplicate_ids"],
            5
        )

        self.assertEqual(
            len(self.get_uniqueness_issues(report)),
            5
        )

    def test_invalid_ids_are_excluded_from_duplicate_comparison(self):
        report = self.assess_ids([
            None,
            True,
            0,
            "101"
        ])

        check = self.get_uniqueness_check(report)

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["checked_records"], 4)
        self.assertEqual(check["failed_records"], 0)

        self.assertEqual(
            report["metrics"]["duplicate_product_ids"],
            0
        )

        self.assertEqual(
            report["metrics"]["products_with_duplicate_ids"],
            0
        )

        self.assertEqual(
            self.get_uniqueness_issues(report),
            []
        )

    def test_quality_issue_records_are_not_counted_twice(self):
        dataset = self.create_dataset([101, 101])

        dataset["products"][0]["price"] = -10

        report = assess_data_quality(
            dataset,
            self.logger
        )

        # Both products have duplicate IDs.
        # The first product also has an invalid price.
        self.assertEqual(
            report["metrics"]["products_with_duplicate_ids"],
            2
        )

        # The first product must still be counted only once
        # in the overall quality-issues metric.
        self.assertEqual(
            report["metrics"]["products_with_quality_issues"],
            2
        )


class TestDataQualityConsistency(unittest.TestCase):

    def setUp(self):
        self.logger = logging.getLogger("test_data_quality")

        self.product = {
            "id": 1,
            "title": "Test Product",
            "category": "beauty",
            "price": 100.0,
            "discountPercentage": 10.0,
            "rating": 4.5,
            "stock": 20,
            "weight": 2,
            "minimumOrderQuantity": 1,
            "availabilityStatus": "In Stock",
            "brand": None,
            "tags": ["beauty", "skincare"],
            "dimensions": {
                "width": 10.0,
                "height": 15.0,
                "depth": 5.0
            },
            "reviews": [],
            "meta": {
                "createdAt": "2025-10-09T14:47:01.588Z",
                "updatedAt": "2026-05-23T11:27:41.868Z",
                "barcode": "0123456789012",
                "qrCode": "https://example.com/qr.png"
            }
        }

        self.dataset = {
            "metadata": {
                "raw_record_count": 1,
                "accepted_record_count": 1,
                "cleaned_record_count": 1,
                "source_record_numbers": [1]
            },
            "products": [self.product]
        }

    def assess_product(self, product):
        dataset = {
            **self.dataset,
            "products": [product]
        }

        return assess_data_quality(
            dataset,
            self.logger
        )

    def get_consistency_check(self, report):
        return next(
            check
            for check in report["checks"]
            if check["check_id"] == "stock_availability_consistency"
        )

    def get_consistency_issues(self, report):
        return [
            issue
            for issue in report["issues"]
            if issue["check_id"] == "stock_availability_consistency"
        ]

    def test_valid_stock_status_combinations_pass(self):

        valid_combinations = [
            (20, "In Stock"),
            (7, "In Stock"),
            (7, "Low Stock"),
            (1, "Low Stock"),
            (0, "Out of Stock")
        ]

        for stock, status in valid_combinations:

            with self.subTest(stock=stock, status=status):

                product = {
                    **self.product,
                    "stock": stock,
                    "availabilityStatus": status
                }

                report = self.assess_product(product)

                check = self.get_consistency_check(report)

                self.assertEqual(check["status"], "passed")
                self.assertEqual(check["failed_records"], 0)
                self.assertEqual(
                    self.get_consistency_issues(report),
                    []
                )

    def test_in_stock_with_zero_stock_fails_consistency(self):

        product = {
            **self.product,
            "stock": 0,
            "availabilityStatus": "In Stock"
        }

        report = self.assess_product(product)

        check = self.get_consistency_check(report)
        issues = self.get_consistency_issues(report)

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["failed_records"], 1)

        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["field"], "availabilityStatus")

    def test_low_stock_with_zero_stock_fails_consistency(self):

        product = {
            **self.product,
            "stock": 0,
            "availabilityStatus": "Low Stock"
        }

        report = self.assess_product(product)

        check = self.get_consistency_check(report)
        issues = self.get_consistency_issues(report)

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["failed_records"], 1)

        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["field"], "availabilityStatus")

    def test_out_of_stock_with_positive_stock_fails_consistency(self):

        product = {
            **self.product,
            "stock": 5,
            "availabilityStatus": "Out of Stock"
        }

        report = self.assess_product(product)

        check = self.get_consistency_check(report)
        issues = self.get_consistency_issues(report)

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["failed_records"], 1)

        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["field"], "availabilityStatus")

    def test_unknown_availability_status_fails_consistency(self):

        product = {
            **self.product,
            "availabilityStatus": "Available"
        }

        report = self.assess_product(product)

        check = self.get_consistency_check(report)
        issues = self.get_consistency_issues(report)

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["failed_records"], 1)

        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["field"], "availabilityStatus")

    def test_missing_stock_fails_consistency(self):

        product = {
            **self.product,
            "stock": None
        }

        report = self.assess_product(product)

        check = self.get_consistency_check(report)
        issues = self.get_consistency_issues(report)

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["failed_records"], 1)

        self.assertTrue(
            any(issue["field"] == "stock" for issue in issues)
        )

    def test_missing_availability_status_fails_consistency(self):

        product = {
            **self.product,
            "availabilityStatus": None
        }

        report = self.assess_product(product)

        check = self.get_consistency_check(report)
        issues = self.get_consistency_issues(report)

        self.assertEqual(check["status"], "failed")
        self.assertEqual(check["failed_records"], 1)

        self.assertTrue(
            any(
                issue["field"] == "availabilityStatus"
                for issue in issues
            )
        )


class TestDataQualityNestedIntegrity(unittest.TestCase):

    def create_valid_product(self):
        """Create a product with valid nested structures."""

        return {
            "id": 1,
            "title": "Test Product",
            "description": "A test product description.",
            "category": "smartphones",
            "price": 99.99,
            "discountPercentage": 10.0,
            "rating": 4.5,
            "stock": 20,
            "tags": ["electronics", "technology"],
            "brand": "Test Brand",
            "sku": "TEST-001",
            "weight": 1,
            "dimensions": {
                "width": 10.0,
                "height": 20.0,
                "depth": 5.0
            },
            "warrantyInformation": "1 year warranty",
            "shippingInformation": "Ships in 2 days",
            "availabilityStatus": "In Stock",
            "reviews": [
                {
                    "rating": 5,
                    "comment": "Excellent product.",
                    "date": "2026-01-01T10:00:00Z",
                    "reviewerName": "John Smith",
                    "reviewerEmail": "john@example.com"
                }
            ],
            "returnPolicy": "30 days",
            "minimumOrderQuantity": 1,
            "meta": {
                "barcode": "1234567890123",
                "createdAt": "2026-01-01T10:00:00Z",
                "updatedAt": "2026-01-02T10:00:00Z",
                "qrCode": "https://example.com/qr/1"
            },
            "images": ["https://example.com/image.jpg"],
            "thumbnail": "https://example.com/thumbnail.jpg"
        }

    def assess_product(self, product):
        """Run data quality assessment for a single product."""

        cleaned_dataset = {
            "metadata": {
                "raw_record_count": 1,
                "accepted_record_count": 1,
                "cleaned_record_count": 1,
                "source_record_numbers": [1]
            },
            "products": [product]
        }

        logger = logging.getLogger("test_data_quality_nested_integrity")

        return assess_data_quality(cleaned_dataset, logger)

    def get_nested_integrity_check(self, report):
        """Get the nested integrity check result."""

        return next(
            check
            for check in report["checks"]
            if check["check_id"] == "nested_integrity"
        )

    def get_nested_integrity_issues(self, report):
        """Get issues produced by the nested integrity check."""

        return [
            issue
            for issue in report["issues"]
            if issue["check_id"] == "nested_integrity"
        ]

    def test_valid_nested_structures_pass_integrity_check(self):

        product = self.create_valid_product()
        report = self.assess_product(product)

        check = self.get_nested_integrity_check(report)

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["failed_records"], 0)

        self.assertEqual(
            self.get_nested_integrity_issues(report),
            []
        )

    def test_missing_dimension_fields_fail_integrity_check(self):

        required_fields = ("width", "height", "depth")

        for field in required_fields:
            with self.subTest(field=field):

                product = self.create_valid_product()
                del product["dimensions"][field]

                report = self.assess_product(product)

                check = self.get_nested_integrity_check(report)
                issues = self.get_nested_integrity_issues(report)

                self.assertEqual(check["status"], "failed")

                self.assertTrue(
                    any(issue["field"] == f"dimensions.{field}"
                        for issue in issues)
                )

    def test_missing_dimension_values_fail_integrity_check(self):

        for value in (None, ""):
            with self.subTest(value=value):

                product = self.create_valid_product()
                product["dimensions"]["width"] = value

                report = self.assess_product(product)

                check = self.get_nested_integrity_check(report)

                self.assertEqual(check["status"], "failed")

    def test_missing_review_required_fields_fail_integrity_check(self):

        required_fields = (
            "rating",
            "comment",
            "date",
            "reviewerName",
            "reviewerEmail"
        )

        for field in required_fields:
            with self.subTest(field=field):

                product = self.create_valid_product()
                del product["reviews"][0][field]

                report = self.assess_product(product)

                check = self.get_nested_integrity_check(report)
                issues = self.get_nested_integrity_issues(report)

                self.assertEqual(check["status"], "failed")

                self.assertTrue(
                    any(issue["field"] == f"reviews[0].{field}"
                        for issue in issues)
                )

    def test_blank_review_text_fields_fail_integrity_check(self):

        text_fields = (
            "comment",
            "reviewerName",
            "reviewerEmail"
        )

        for field in text_fields:
            with self.subTest(field=field):

                product = self.create_valid_product()
                product["reviews"][0][field] = "   "

                report = self.assess_product(product)

                check = self.get_nested_integrity_check(report)

                self.assertEqual(check["status"], "failed")

    def test_invalid_review_date_fails_integrity_check(self):

        product = self.create_valid_product()
        product["reviews"][0]["date"] = "not-a-valid-date"

        report = self.assess_product(product)

        check = self.get_nested_integrity_check(report)
        issues = self.get_nested_integrity_issues(report)

        self.assertEqual(check["status"], "failed")

        self.assertTrue(
            any(issue["field"] == "reviews[0].date"
                for issue in issues)
        )

    def test_missing_meta_required_fields_fail_integrity_check(self):

        required_fields = (
            "barcode",
            "createdAt",
            "updatedAt",
            "qrCode"
        )

        for field in required_fields:
            with self.subTest(field=field):

                product = self.create_valid_product()
                del product["meta"][field]

                report = self.assess_product(product)

                check = self.get_nested_integrity_check(report)
                issues = self.get_nested_integrity_issues(report)

                self.assertEqual(check["status"], "failed")

                self.assertTrue(
                    any(issue["field"] == f"meta.{field}"
                        for issue in issues)
                )

    def test_blank_meta_barcode_and_qrcode_fail_integrity_check(self):

        fields = ("barcode", "qrCode")

        for field in fields:
            with self.subTest(field=field):

                product = self.create_valid_product()
                product["meta"][field] = "   "

                report = self.assess_product(product)

                check = self.get_nested_integrity_check(report)

                self.assertEqual(check["status"], "failed")

    def test_invalid_meta_timestamps_fail_integrity_check(self):

        timestamp_fields = ("createdAt", "updatedAt")

        for field in timestamp_fields:
            with self.subTest(field=field):

                product = self.create_valid_product()
                product["meta"][field] = "not-a-valid-date"

                report = self.assess_product(product)

                check = self.get_nested_integrity_check(report)
                issues = self.get_nested_integrity_issues(report)

                self.assertEqual(check["status"], "failed")

                self.assertTrue(
                    any(issue["field"] == f"meta.{field}"
                        for issue in issues)
                )



class TestDataQualityLineageIntegrity(unittest.TestCase):

    def create_dataset(self, metadata=None, products=None):
        """Create a dataset with valid lineage metadata by default."""

        if products is None:
            products = [
                {"id": 1},
                {"id": 2}
            ]

        if metadata is None:
            metadata = {
                "raw_record_count": 5,
                "accepted_record_count": 2,
                "cleaned_record_count": 2,
                "source_record_numbers": [1, 5]
            }

        return {
            "metadata": metadata,
            "products": products
        }

    def assess_dataset(self, dataset):
        """Run data quality assessment."""

        logger = logging.getLogger("test_data_quality_lineage")

        return assess_data_quality(dataset, logger)

    def get_lineage_check(self, report):
        """Get the lineage integrity check."""

        return next(
            check
            for check in report["checks"]
            if check["check_id"] == "lineage_integrity"
        )

    def assert_lineage_fails(self, metadata, products=None):
        """Assert that invalid lineage metadata fails the check."""

        dataset = self.create_dataset(
            metadata=metadata,
            products=products
        )

        report = self.assess_dataset(dataset)
        check = self.get_lineage_check(report)

        self.assertEqual(check["status"], "failed")

    def test_valid_lineage_metadata_passes(self):

        dataset = self.create_dataset()

        report = self.assess_dataset(dataset)
        check = self.get_lineage_check(report)

        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["failed_records"], 0)

    def test_raw_record_count_must_not_be_less_than_accepted_count(self):

        metadata = {
            "raw_record_count": 1,
            "accepted_record_count": 2,
            "cleaned_record_count": 2,
            "source_record_numbers": [1, 2]
        }

        self.assert_lineage_fails(metadata)

    def test_accepted_record_count_must_match_product_count(self):

        metadata = {
            "raw_record_count": 5,
            "accepted_record_count": 3,
            "cleaned_record_count": 2,
            "source_record_numbers": [1, 5]
        }

        self.assert_lineage_fails(metadata)

    def test_cleaned_record_count_must_match_product_count(self):

        metadata = {
            "raw_record_count": 5,
            "accepted_record_count": 2,
            "cleaned_record_count": 3,
            "source_record_numbers": [1, 5]
        }

        self.assert_lineage_fails(metadata)

    def test_missing_lineage_metadata_fields_fail_integrity_check(self):

        required_fields = (
            "raw_record_count",
            "accepted_record_count",
            "cleaned_record_count",
            "source_record_numbers"
        )

        for field in required_fields:
            with self.subTest(field=field):

                metadata = {
                    "raw_record_count": 5,
                    "accepted_record_count": 2,
                    "cleaned_record_count": 2,
                    "source_record_numbers": [1, 5]
                }

                del metadata[field]

                self.assert_lineage_fails(metadata)

    def test_lineage_counts_must_be_valid_non_negative_integers(self):

        invalid_values = (
            -1,
            2.5,
            "2",
            True,
            None
        )

        for field in (
            "raw_record_count",
            "accepted_record_count",
            "cleaned_record_count"
        ):
            for value in invalid_values:
                with self.subTest(field=field, value=value):

                    metadata = {
                        "raw_record_count": 5,
                        "accepted_record_count": 2,
                        "cleaned_record_count": 2,
                        "source_record_numbers": [1, 5]
                    }

                    metadata[field] = value

                    self.assert_lineage_fails(metadata)

    def test_source_record_numbers_must_be_a_list(self):

        invalid_values = (
            None,
            "1, 5",
            {"first": 1, "last": 5},
            5
        )

        for value in invalid_values:
            with self.subTest(value=value):

                metadata = {
                    "raw_record_count": 5,
                    "accepted_record_count": 2,
                    "cleaned_record_count": 2,
                    "source_record_numbers": value
                }

                self.assert_lineage_fails(metadata)

    def test_source_record_numbers_length_must_match_product_count(self):

        metadata = {
            "raw_record_count": 5,
            "accepted_record_count": 2,
            "cleaned_record_count": 2,
            "source_record_numbers": [1]
        }

        self.assert_lineage_fails(metadata)

    def test_source_record_numbers_must_be_positive_exact_integers(self):

        invalid_values = (
            0,
            -1,
            1.5,
            True,
            "1",
            None
        )

        for value in invalid_values:
            with self.subTest(value=value):

                metadata = {
                    "raw_record_count": 5,
                    "accepted_record_count": 1,
                    "cleaned_record_count": 1,
                    "source_record_numbers": [value]
                }

                self.assert_lineage_fails(
                    metadata,
                    products=[{"id": 1}]
                )

    def test_duplicate_source_record_numbers_fail_integrity_check(self):

        metadata = {
            "raw_record_count": 5,
            "accepted_record_count": 2,
            "cleaned_record_count": 2,
            "source_record_numbers": [1, 1]
        }

        self.assert_lineage_fails(metadata)

    def test_source_record_numbers_must_not_exceed_raw_record_count(self):

        metadata = {
            "raw_record_count": 4,
            "accepted_record_count": 2,
            "cleaned_record_count": 2,
            "source_record_numbers": [1, 5]
        }

        self.assert_lineage_fails(metadata)


if __name__ == "__main__":
    unittest.main()
