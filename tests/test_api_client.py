# I made ChatGPT Generate this test_api_client.py for me to test my code
# To test this on the api_client.py code, run this on your terminal at the project root: 

# python -m unittest discover -s tests -p "test_*.py" -v
# or 
# python -m unittest tests.test_api_client -v
# or
# python -m unittest discover -s tests -p "test_api_client.py" -v

# Addition stuff:
'''
لمطلوب	الأمر
تشغيل كل الاختبارات	python -m unittest discover -s tests -p "test_*.py" -v
تشغيل ملف محدد	python -m unittest tests.test_api_client -v
تشغيل الاختبارات باختصار	python -m unittest discover -s tests
عرض المساعدة	python -m unittest -h
'''
"""test_saves_raw_snapshot_and_metadata: يتأكد من حفظ الملف والـMetadata.



test_preserves_original_product_records: يتأكد من عدم تغيير البيانات الأصلية.



test_creates_output_directory: يتأكد من إنشاء المسار عند عدم وجوده.



test_creates_separate_snapshot_files: يتأكد من إنشاء ملف منفصل لكل عملية جمع.
"""

import logging
import unittest
from datetime import datetime, timezone
from unittest.mock import Mock, patch
import requests

from src.api_client import (
    get_json,
    calculate_retry_delay,
    get_retry_after_seconds,
    MAX_RETRIES,
    MAX_DELAY,
)


class TestGetJson(unittest.TestCase):

    def setUp(self):
        # Mock the HTTP session and logger
        self.session = Mock(spec=requests.Session)
        self.logger = Mock(spec=logging.Logger)

        # Prevent real waiting during retry tests
        sleep_patcher = patch("src.api_client.time.sleep")
        self.mock_sleep = sleep_patcher.start()
        self.addCleanup(sleep_patcher.stop)

        # Make retry delays deterministic
        delay_patcher = patch(
            "src.api_client.calculate_retry_delay",
            return_value=0.5
        )
        self.mock_delay = delay_patcher.start()
        self.addCleanup(delay_patcher.stop)

        self.url = "https://dummyjson.com/products"
        self.params = {"limit": 50, "skip": 0}
        self.expected_data = {
            "products": [{"id": 1, "title": "Test Product"}],
            "total": 1,
            "skip": 0,
            "limit": 50,
        }

    @staticmethod
    def make_successful_response(data=None):
        """Create a simulated successful HTTP response."""

        response = Mock()
        response.status_code = 200
        response.raise_for_status.return_value = None
        response.json.return_value = (
            data if data is not None else {
                "products": [],
                "total": 0
            }
        )

        return response

    @staticmethod
    def make_http_error(status_code, headers=None):
        """Create an HTTPError with an associated response."""

        error_response = requests.Response()
        error_response.status_code = status_code
        error_response.headers.update(headers or {})

        return requests.exceptions.HTTPError(
            f"HTTP {status_code}",
            response=error_response
        )

    def call_get_json(self):
        return get_json(
            session=self.session,
            url=self.url,
            params=self.params,
            logger=self.logger,
            timeout=20
        )

    # --------------------------------------------------
    # 1. Successful request
    # --------------------------------------------------

    def test_successful_request(self):

        self.session.get.return_value = (
            self.make_successful_response(self.expected_data)
        )

        result = self.call_get_json()

        self.assertEqual(result, self.expected_data)
        self.session.get.assert_called_once()

        self.session.get.assert_called_once_with(
            self.url,
            params=self.params,
            timeout=20
        )

    # --------------------------------------------------
    # 2. Timeout followed by success
    # --------------------------------------------------

    def test_timeout_then_success(self):

        self.session.get.side_effect = [
            requests.exceptions.Timeout("Connection timed out"),
            self.make_successful_response(self.expected_data)
        ]

        result = self.call_get_json()

        self.assertEqual(result, self.expected_data)
        self.assertEqual(self.session.get.call_count, 2)
        self.mock_sleep.assert_called_once_with(0.5)

    # --------------------------------------------------
    # 3. Connection Error followed by success
    # --------------------------------------------------

    def test_connection_error_then_success(self):

        self.session.get.side_effect = [
            requests.exceptions.ConnectionError("Network unavailable"),
            self.make_successful_response(self.expected_data)
        ]

        result = self.call_get_json()

        self.assertEqual(result, self.expected_data)
        self.assertEqual(self.session.get.call_count, 2)

    # --------------------------------------------------
    # 4-9. Retryable HTTP status codes
    # --------------------------------------------------

    def test_retryable_http_status_codes(self):

        retryable_status_codes = [
            408, 429, 500, 502, 503, 504
        ]

        for status_code in retryable_status_codes:

            with self.subTest(status_code=status_code):

                self.session.reset_mock()
                self.session.get.side_effect = [
                    self.make_http_error(status_code),
                    self.make_successful_response(self.expected_data)
                ]

                result = self.call_get_json()

                self.assertEqual(result, self.expected_data)
                self.assertEqual(self.session.get.call_count, 2)

    # --------------------------------------------------
    # 10-13. Non-retryable HTTP status codes
    # --------------------------------------------------

    def test_non_retryable_http_status_codes(self):

        non_retryable_status_codes = [
            400, 401, 403, 404
        ]

        for status_code in non_retryable_status_codes:

            with self.subTest(status_code=status_code):

                self.session.reset_mock()
                self.session.get.side_effect = (
                    self.make_http_error(status_code)
                )

                with self.assertRaises(
                    requests.exceptions.HTTPError
                ):
                    self.call_get_json()

                self.session.get.assert_called_once()

    # --------------------------------------------------
    # 14. Timeout on all attempts
    # --------------------------------------------------

    def test_timeout_exhausts_all_attempts(self):

        self.session.get.side_effect = (
            requests.exceptions.Timeout("Connection timed out")
        )

        with self.assertRaises(requests.exceptions.Timeout):
            self.call_get_json()

        self.assertEqual(
            self.session.get.call_count,
            MAX_RETRIES + 1
        )

    # --------------------------------------------------
    # 15. HTTP 503 on all attempts
    # --------------------------------------------------

    def test_http_503_exhausts_all_attempts(self):

        self.session.get.side_effect = (
            self.make_http_error(503)
        )

        with self.assertRaises(
            requests.exceptions.HTTPError
        ):
            self.call_get_json()

        self.assertEqual(
            self.session.get.call_count,
            MAX_RETRIES + 1
        )

    # --------------------------------------------------
    # 16. Other RequestException
    # --------------------------------------------------

    def test_unclassified_request_exception(self):

        self.session.get.side_effect = (
            requests.exceptions.RequestException(
                "Unexpected request failure"
            )
        )

        with self.assertRaises(
            requests.exceptions.RequestException
        ):
            self.call_get_json()

        self.session.get.assert_called_once()

    # --------------------------------------------------
    # 17. Invalid JSON
    # --------------------------------------------------

    def test_invalid_json_response(self):

        response = self.make_successful_response()
        response.json.side_effect = ValueError("Invalid JSON")

        self.session.get.return_value = response

        with self.assertRaises(ValueError):
            self.call_get_json()

        self.session.get.assert_called_once()

    # --------------------------------------------------
    # 18. JSON root is not a dictionary
    # --------------------------------------------------

    def test_json_root_is_not_dictionary(self):

        response = self.make_successful_response(
            data=[{"id": 1}]
        )

        self.session.get.return_value = response

        with self.assertRaises(ValueError):
            self.call_get_json()

        self.session.get.assert_called_once()

    # --------------------------------------------------
    # 19. HTTPError without an associated response
    # --------------------------------------------------

    def test_http_error_without_response(self):

        error = requests.exceptions.HTTPError(
            "HTTP error without response"
        )

        self.session.get.side_effect = error

        with self.assertRaises(
            requests.exceptions.HTTPError
        ):
            self.call_get_json()

        self.session.get.assert_called_once()

    # --------------------------------------------------
    # 20. Retry-After in seconds followed by success
    # --------------------------------------------------

    def test_retry_after_seconds_then_success(self):

        self.session.get.side_effect = [
            self.make_http_error(
                429,
                headers={"Retry-After": "10"}
            ),
            self.make_successful_response(self.expected_data)
        ]

        result = self.call_get_json()

        self.assertEqual(result, self.expected_data)
        self.assertEqual(self.session.get.call_count, 2)

        self.mock_sleep.assert_called_once_with(10.0)
        self.mock_delay.assert_not_called()

    # --------------------------------------------------
    # 21. Retry-After HTTP-date followed by success
    # --------------------------------------------------

    @patch("src.api_client.datetime")
    def test_retry_after_http_date_then_success(
        self,
        mock_datetime
    ):

        fixed_now = datetime(
            2026, 12, 1, 10, 0, 0,
            tzinfo=timezone.utc
        )

        mock_datetime.now.return_value = fixed_now

        self.session.get.side_effect = [
            self.make_http_error(
                429,
                headers={
                    "Retry-After": "Tue, 01 Dec 2026 10:00:10 GMT"
                }
            ),
            self.make_successful_response(self.expected_data)
        ]

        result = self.call_get_json()

        self.assertEqual(result, self.expected_data)
        self.assertEqual(self.session.get.call_count, 2)

        self.mock_sleep.assert_called_once_with(10.0)
        self.mock_delay.assert_not_called()

    # --------------------------------------------------
    # 22. Missing Retry-After uses local backoff
    # --------------------------------------------------

    def test_missing_retry_after_uses_backoff(self):

        self.session.get.side_effect = [
            self.make_http_error(429),
            self.make_successful_response(self.expected_data)
        ]

        result = self.call_get_json()

        self.assertEqual(result, self.expected_data)

        self.mock_delay.assert_called_once_with(1)
        self.mock_sleep.assert_called_once_with(0.5)

    # --------------------------------------------------
    # 23. Invalid Retry-After uses local backoff
    # --------------------------------------------------

    def test_invalid_retry_after_uses_backoff(self):

        self.session.get.side_effect = [
            self.make_http_error(
                429,
                headers={"Retry-After": "not-a-valid-date"}
            ),
            self.make_successful_response(self.expected_data)
        ]

        result = self.call_get_json()

        self.assertEqual(result, self.expected_data)

        self.mock_delay.assert_called_once_with(1)
        self.mock_sleep.assert_called_once_with(0.5)

    # --------------------------------------------------
    # 24. Retry-After is respected until attempts are exhausted
    # --------------------------------------------------

    def test_retry_after_exhausts_all_attempts(self):

        self.session.get.side_effect = self.make_http_error(
            429,
            headers={"Retry-After": "10"}
        )

        with self.assertRaises(
            requests.exceptions.HTTPError
        ):
            self.call_get_json()

        self.assertEqual(
            self.session.get.call_count,
            MAX_RETRIES + 1
        )

        self.assertEqual(
            self.mock_sleep.call_count,
            MAX_RETRIES
        )

        for sleep_call in self.mock_sleep.call_args_list:
            self.assertEqual(sleep_call.args, (10.0,))

        self.mock_delay.assert_not_called()


class TestRetryDelay(unittest.TestCase):

    @patch("src.api_client.random.uniform")
    def test_additive_jitter_uses_expected_backoff_bounds(
        self,
        mock_uniform
    ):
        mock_uniform.return_value = 0.5

        expected_bounds = [
            (0.1, 2),
            (1, 3),
            (3, 5),
            (7, 9),
            (7, 9),
        ]

        for retry_number, bounds in enumerate(
            expected_bounds,
            start=1
        ):
            with self.subTest(retry_number=retry_number):
                delay = calculate_retry_delay(retry_number)

                self.assertEqual(delay, 0.5)
                mock_uniform.assert_called_with(*bounds)

    def test_max_delay_configuration(self):
        self.assertEqual(MAX_DELAY, 8)


class TestRetryAfter(unittest.TestCase):

    # --------------------------------------------------
    # 25. Retry-After seconds format
    # --------------------------------------------------

    def test_retry_after_seconds_format(self):

        response = requests.Response()
        response.headers["Retry-After"] = "10"

        result = get_retry_after_seconds(response)

        self.assertEqual(result, 10.0)
        self.assertIsInstance(result, float)

    # --------------------------------------------------
    # 26. Retry-After HTTP-date format
    # --------------------------------------------------

    @patch("src.api_client.datetime")
    def test_retry_after_http_date_format(
        self,
        mock_datetime
    ):

        fixed_now = datetime(
            2026, 12, 1, 10, 0, 0,
            tzinfo=timezone.utc
        )

        mock_datetime.now.return_value = fixed_now

        response = requests.Response()
        response.headers["Retry-After"] = (
            "Tue, 01 Dec 2026 10:00:10 GMT"
        )

        result = get_retry_after_seconds(response)

        self.assertEqual(result, 10.0)

    # --------------------------------------------------
    # 27. Missing Retry-After header
    # --------------------------------------------------

    def test_missing_retry_after_header(self):

        response = requests.Response()

        result = get_retry_after_seconds(response)

        self.assertIsNone(result)

    # --------------------------------------------------
    # 28. Invalid Retry-After header
    # --------------------------------------------------

    def test_invalid_retry_after_header(self):

        response = requests.Response()
        response.headers["Retry-After"] = "invalid-value"

        result = get_retry_after_seconds(response)

        self.assertIsNone(result)

    # --------------------------------------------------
    # 29. Negative Retry-After seconds
    # --------------------------------------------------

    def test_negative_retry_after_seconds(self):

        response = requests.Response()
        response.headers["Retry-After"] = "-10"

        result = get_retry_after_seconds(response)

        self.assertIsNone(result)

    # --------------------------------------------------
    # 30. Retry-After date in the past
    # --------------------------------------------------

    @patch("src.api_client.datetime")
    def test_retry_after_http_date_in_the_past(
        self,
        mock_datetime
    ):

        fixed_now = datetime(
            2026, 12, 1, 10, 0, 10,
            tzinfo=timezone.utc
        )

        mock_datetime.now.return_value = fixed_now

        response = requests.Response()
        response.headers["Retry-After"] = (
            "Tue, 01 Dec 2026 10:00:00 GMT"
        )

        result = get_retry_after_seconds(response)

        self.assertEqual(result, 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)