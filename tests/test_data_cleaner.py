'''
الدالة clean_text() اجتازت اختبارات الحالات التالية:
- إزالة المسافات من بداية ونهاية النص.
- الحفاظ على المسافات الداخلية.
- الحفاظ على Capitalization وPunctuation.
- التعامل مع Tabs وNewlines.
- إرجاع String فارغ عند استقبال Whitespace فقط.
- الحفاظ على None والقيم غير النصية.
- تحقيق Idempotency.
'''
import unittest

from src.data_cleaner import (
    clean_text,
    clean_optional_text,
    clean_tags,
    clean_product_text_fields,
    clean_products
)

class TestCleanText(unittest.TestCase):


    # tests for clean_test
    def test_removes_leading_and_trailing_whitespace(self):
        result = clean_text("  Samsung Phone  ")
        self.assertEqual(result, "Samsung Phone")

    def test_preserves_internal_whitespace(self):
        result = clean_text("Wireless   Gaming Mouse")
        self.assertEqual(result, "Wireless   Gaming Mouse")

    def test_preserves_capitalization_and_punctuation(self):
        result = clean_text("  iPhone 16 Pro!  ")
        self.assertEqual(result, "iPhone 16 Pro!")

    def test_removes_tabs_and_newlines_at_boundaries(self):
        result = clean_text("\t Product Name \n")
        self.assertEqual(result, "Product Name")

    def test_returns_empty_string_for_whitespace_only(self):
        result = clean_text("   ")
        self.assertEqual(result, "")

    def test_returns_none_unchanged(self):
        result = clean_text(None)
        self.assertIsNone(result)

    def test_returns_non_string_values_unchanged(self):
        self.assertEqual(clean_text(299.99), 299.99)
        self.assertEqual(clean_text(10), 10)

    def test_cleaning_is_idempotent(self):
        original = "  Samsung Phone  "

        first_result = clean_text(original)
        second_result = clean_text(first_result)

        self.assertEqual(first_result, second_result)


    # tests for clean_optional_text
    def test_cleans_optional_text(self):
        self.assertEqual(
            clean_optional_text("  Samsung  "),
            "Samsung"
        )

    def test_converts_whitespace_only_to_none(self):
        self.assertIsNone(clean_optional_text("   "))

    def test_preserves_none(self):
        self.assertIsNone(clean_optional_text(None))

    def test_preserves_non_string_values(self):
        self.assertEqual(clean_optional_text(299.99), 299.99)
        self.assertEqual(clean_optional_text(10), 10)

    def test_optional_text_cleaning_is_idempotent(self):
        original = "  Samsung  "

        first_result = clean_optional_text(original)
        second_result = clean_optional_text(first_result)

        self.assertEqual(first_result, second_result)


    
    # Tests for clean_tags

    def test_cleans_list_of_tags_and_preserves_order(self):
        result, issues = clean_tags([
            "  phones  ",
            "electronics",
            " accessories "
        ])

        self.assertEqual(
            result,
            ["phones", "electronics", "accessories"]
        )

    def test_converts_scalar_string_to_list(self):
        result, issues = clean_tags(" electronics ")

        self.assertEqual(result, ["electronics"])
        self.assertIn(
            "normalized_scalar_to_list",
            [issue["action"] for issue in issues]
        )

    def test_converts_numeric_scalar_to_string_list(self):
        result, issues = clean_tags(123)

        self.assertEqual(result, ["123"])

    def test_none_is_normalized_to_empty_list(self):
        result, issues = clean_tags(None)

        self.assertEqual(result, [])
        self.assertEqual(
            issues[0]["action"],
            "normalized_none_to_empty_list"
        )

    def test_unsupported_scalar_is_not_converted_to_string(self):
        result, issues = clean_tags({"category": "electronics"})

        self.assertEqual(result, [])
        self.assertEqual(
            issues[0]["action"],
            "removed_unsupported_tags_value"
        )

    def test_converts_numeric_list_items_to_strings(self):
        result, issues = clean_tags(["phones", 123, 4.5])

        self.assertEqual(result, ["phones", "123", "4.5"])

    def test_removes_empty_and_unsupported_items(self):
        result, issues = clean_tags([
            "phones",
            "   ",
            None,
            True,
            {"tag": "electronics"},
            ["nested"]
        ])

        self.assertEqual(result, ["phones"])
        self.assertEqual(len(issues), 5)

    def test_detects_duplicates_after_trimming_and_retains_them(self):
        result, issues = clean_tags([
            " electronics ",
            "electronics"
        ])

        self.assertEqual(
            result,
            ["electronics", "electronics"]
        )

        self.assertIn(
            "duplicate_tag_detected_retained",
            [issue["action"] for issue in issues]
        )

    def test_does_not_treat_different_capitalization_as_duplicate(self):
        result, issues = clean_tags([
            "Electronics",
            "electronics"
        ])

        self.assertEqual(
            result,
            ["Electronics", "electronics"]
        )

        self.assertNotIn(
            "duplicate_tag_detected_retained",
            [issue["action"] for issue in issues]
        )

    def test_clean_tags_is_idempotent(self):
        original = [" phones ", "electronics", 123]

        first_result, _ = clean_tags(original)
        second_result, second_issues = clean_tags(first_result)

        self.assertEqual(first_result, second_result)
        self.assertEqual(second_issues, [])

    
    def test_records_whitespace_cleaning_issues(self):
        result, issues = clean_tags([
            " phones ",
            "electronics",
            " accessories "
        ])

        self.assertEqual(
            result,
            ["phones", "electronics", "accessories"]
        )

        actions = [issue["action"] for issue in issues]

        self.assertEqual(
            actions.count("trimmed_tag_whitespace"),
            2
        )

    def test_records_numeric_conversion_issues(self):
        result, issues = clean_tags(["phones", 123, 4.5])

        self.assertEqual(result, ["phones", "123", "4.5"])

        actions = [issue["action"] for issue in issues]

        self.assertEqual(
            actions.count("converted_tag_to_string"),
            2
        )

    def test_duplicate_issue_records_correct_indices(self):
        result, issues = clean_tags([
            " electronics ",
            "electronics"
        ])

        duplicate_issues = [
            issue for issue in issues
            if issue["action"] == "duplicate_tag_detected_retained"
        ]

        self.assertEqual(len(duplicate_issues), 1)
        self.assertEqual(duplicate_issues[0]["item_index"], 1)
        self.assertEqual(duplicate_issues[0]["duplicate_of_index"], 0)



# Test clean_product_text_fields
class TestCleanProductTextFields(unittest.TestCase):

    def test_cleans_standard_text_fields(self):
        product = {
            "id": 1,
            "title": "  Samsung Phone  ",
            "description": "  A great phone.  ",
            "category": "  smartphones  ",
            "sku": "  SAM-001  ",
            "brand": "Samsung"
        }

        cleaned_product, issues = clean_product_text_fields(product)

        self.assertEqual(cleaned_product["title"], "Samsung Phone")
        self.assertEqual(cleaned_product["description"], "A great phone.")
        self.assertEqual(cleaned_product["category"], "smartphones")
        self.assertEqual(cleaned_product["sku"], "SAM-001")

        self.assertEqual(len(issues), 4)

    def test_original_product_remains_unchanged(self):
        product = {
            "id": 1,
            "title": "  Samsung Phone  ",
            "brand": "  Samsung  "
        }

        cleaned_product, _ = clean_product_text_fields(product)

        self.assertEqual(product["title"], "  Samsung Phone  ")
        self.assertEqual(product["brand"], "  Samsung  ")

        self.assertEqual(cleaned_product["title"], "Samsung Phone")
        self.assertEqual(cleaned_product["brand"], "Samsung")

    def test_missing_brand_is_normalized_to_none(self):
        product = {
            "id": 1,
            "title": "Samsung Phone"
        }

        cleaned_product, issues = clean_product_text_fields(product)

        self.assertIsNone(cleaned_product["brand"])

        self.assertEqual(
            issues[0]["action"],
            "normalized_missing_optional_text_to_none"
        )

    def test_whitespace_only_brand_is_normalized_to_none(self):
        product = {
            "id": 1,
            "title": "Samsung Phone",
            "brand": "   "
        }

        cleaned_product, issues = clean_product_text_fields(product)

        self.assertIsNone(cleaned_product["brand"])

        self.assertEqual(
            issues[0]["action"],
            "normalized_empty_optional_text_to_none"
        )

    def test_existing_none_brand_is_preserved_without_issue(self):
        product = {
            "id": 1,
            "title": "Samsung Phone",
            "brand": None
        }

        cleaned_product, issues = clean_product_text_fields(product)

        self.assertIsNone(cleaned_product["brand"])
        self.assertEqual(issues, [])

    def test_missing_non_brand_fields_are_not_added(self):
        product = {
            "id": 1,
            "brand": None
        }

        cleaned_product, issues = clean_product_text_fields(product)

        self.assertNotIn("title", cleaned_product)
        self.assertNotIn("description", cleaned_product)
        self.assertNotIn("category", cleaned_product)
        self.assertNotIn("sku", cleaned_product)

        self.assertEqual(issues, [])

    def test_non_string_values_are_preserved(self):
        product = {
            "id": 1,
            "title": "Samsung Phone",
            "category": 123,
            "brand": 456
        }

        cleaned_product, issues = clean_product_text_fields(product)

        self.assertEqual(cleaned_product["category"], 123)
        self.assertEqual(cleaned_product["brand"], 456)

        self.assertEqual(
            [issue["field"] for issue in issues],
            ["category", "brand"]
        )

        self.assertTrue(
            all(
                issue["action"] == "preserved_unexpected_text_type"
                for issue in issues
            )
        )

        

        self.assertEqual(cleaned_product["category"], 123)
        self.assertEqual(cleaned_product["brand"], 456)
        self.assertEqual(
            [issue["field"] for issue in issues],
            ["category", "brand"]
        )
        self.assertTrue(
            all(
                issue["action"] == "preserved_unexpected_text_type"
                for issue in issues
            )
        )

    def test_nested_data_is_deep_copied(self):
        product = {
            "id": 1,
            "title": "Samsung Phone",
            "meta": {
                "barcode": "123456"
            },
            "reviews": [
                {"rating": 5}
            ]
        }

        cleaned_product, _ = clean_product_text_fields(product)

        self.assertEqual(cleaned_product["meta"], product["meta"])
        self.assertEqual(cleaned_product["reviews"], product["reviews"])

        self.assertIsNot(cleaned_product["meta"], product["meta"])
        self.assertIsNot(cleaned_product["reviews"], product["reviews"])

        cleaned_product["meta"]["barcode"] = "999999"

        self.assertEqual(product["meta"]["barcode"], "123456")

    def test_rejects_non_dictionary_input(self):
        with self.assertRaises(TypeError):
            clean_product_text_fields(
                ["Samsung Phone"]   # type: ignore[arg-type]
                )


    # test tags cleaning and collection of issues
    def test_cleans_tags_and_merges_cleaning_issues(self):
        product = {
            "id": 1,
            "title": "  Samsung Phone  ",
            "tags": [
                " phones ",
                "electronics",
                "electronics",
                "   "
            ]
        }

        cleaned_product, issues = clean_product_text_fields(product)

        self.assertEqual(
            cleaned_product["title"],
            "Samsung Phone"
        )

        self.assertEqual(
            cleaned_product["tags"],
            ["phones", "electronics", "electronics"]
        )

        tag_issues = [
            issue for issue in issues
            if issue["field"] == "tags"
        ]

        self.assertEqual(
            [issue["action"] for issue in tag_issues],
            [
                "trimmed_tag_whitespace",
                "duplicate_tag_detected_retained",
                "removed_empty_tag"
            ]
        )

        self.assertEqual(
            [issue["field"] for issue in issues],
            ["title", "brand", "tags", "tags", "tags"]
        )

        # The original product must remain unchanged.
        self.assertEqual(
            product["tags"],
            [" phones ", "electronics", "electronics", "   "]
        )


    # Testing the Tags that contains None
    def test_normalizes_none_tags_to_empty_list(self):
        product = {
            "id": 1,
            "title": "Samsung Phone",
            "tags": None
        }

        cleaned_product, issues = clean_product_text_fields(product)

        self.assertEqual(cleaned_product["tags"], [])

        tag_issues = [
            issue for issue in issues
            if issue["field"] == "tags"
        ]

        self.assertEqual(len(tag_issues), 1)

        self.assertEqual(
            tag_issues[0]["action"],
            "normalized_none_to_empty_list"
        ) 

        self.assertEqual(
            [issue["field"] for issue in issues],
            ["brand", "tags"]
        )


    #------------------------------------
    def test_missing_tags_field_is_not_added(self):
        product = {
            "id": 1,
            "title": "Samsung Phone",
            "brand": None
        }

        cleaned_product, issues = clean_product_text_fields(product)

        self.assertNotIn("tags", cleaned_product)
        self.assertIsNone(cleaned_product["brand"])
        self.assertEqual(issues, [])


class TestCleanProducts(unittest.TestCase):

    def test_cleans_multiple_products_and_attaches_record_context(self):

        products = [
            {
                "id": 101,
                "title": "Samsung Phone",
                "brand": "Samsung",
                "tags": [" phones "]
            },
            {
                "id": 202,
                "title": "  Apple Tablet  ",
                "brand": "Apple"
            }
        ]

        cleaned_products, issues = clean_products(products)

        self.assertEqual(len(cleaned_products), 2)

        self.assertEqual(
            cleaned_products[0]["tags"],
            ["phones"]
        )

        self.assertEqual(
            cleaned_products[1]["title"],
            "Apple Tablet"
        )

        self.assertEqual(
            [issue["record_number"] for issue in issues],
            [1, 2]
        )

        self.assertEqual(
            [issue["product_id"] for issue in issues],
            [101, 202]
        )

        self.assertEqual(
            [issue["field"] for issue in issues],
            ["tags", "title"]
        )

        # Original records must remain unchanged.
        self.assertEqual(products[0]["tags"], [" phones "])
        self.assertEqual(products[1]["title"], "  Apple Tablet  ")


    def test_returns_empty_results_for_empty_products_list(self):

        cleaned_products, issues = clean_products([])

        self.assertEqual(cleaned_products, [])
        self.assertEqual(issues, [])


    def test_rejects_non_list_input(self):

        with self.assertRaises(TypeError):
            clean_products(
                {"id": 1}  # type: ignore[arg-type]
            )


    def test_rejects_non_dictionary_product(self):

        products = [
            {"id": 101, "title": "Samsung Phone", "brand": None},
            None
        ]

        with self.assertRaisesRegex(
            TypeError,
            "Product at record 2 must be a dictionary"
        ):
            clean_products(products)  # type: ignore[list-item]


    def test_preserves_one_output_record_per_input_record(self):

        products = [
            {"id": 101, "title": "Phone", "brand": None},
            {"id": 102, "title": "Tablet", "brand": None},
            {"id": 103, "title": "Laptop", "brand": None}
        ]

        cleaned_products, issues = clean_products(products)

        self.assertEqual(len(cleaned_products), len(products))

        self.assertEqual(
            [product["id"] for product in cleaned_products],
            [101, 102, 103]
        )

    def test_preserves_original_source_record_numbers(self):

        products = [
            {
                "id": 101,
                "title": "  Samsung Phone  ",
                "brand": None
            },
            {
                "id": 202,
                "title": "  Apple Tablet  ",
                "brand": None
            }
        ]

        cleaned_products, issues = clean_products(
            products=products,
            source_record_numbers=[1, 3]
        )

        self.assertEqual(
            [product["id"] for product in cleaned_products],
            [101, 202]
        )

        self.assertEqual(
            [issue["record_number"] for issue in issues],
            [1, 3]
        )

    def test_rejects_mismatched_source_record_numbers(self):

        products = [
            {"id": 101, "title": "Phone", "brand": None},
            {"id": 202, "title": "Tablet", "brand": None}
        ]

        with self.assertRaisesRegex(
            ValueError,
            "must match the number of products"
        ):
            clean_products(
                products=products,
                source_record_numbers=[1]
            )







if __name__ == "__main__":
    unittest.main()
