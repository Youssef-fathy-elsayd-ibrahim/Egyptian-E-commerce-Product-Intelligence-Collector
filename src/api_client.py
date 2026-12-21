import logging
import requests
import time
import random
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

# Retry Configurations
MAX_RETRIES = 3
BASE_DELAY = 1
MAX_DELAY = 8
JITTER = 1

RETRYABLE_STATUS_CODES = {
    408,  # Request Timeout
    429,  # Too Many Requests
    500,  # Internal Server Error
    502,  # Bad Gateway
    503,  # Service Unavailable
    504   # Gateway Timeout
}

def calculate_retry_delay(retry_number: int) -> float:
    """
    Args:
        retry_number (int): _description_

    Returns:
        float: _description_
    
    Calculate exponential backoff delay using Symmetric / Additive jitter.
    """

    max_wait = min(MAX_DELAY, BASE_DELAY * (2 ** (retry_number - 1)))

    
    return random.uniform(max(0.1, max_wait - JITTER), (max_wait + JITTER) )


def get_retry_after_seconds(response: requests.Response) -> float | None:
    """
    Extract the Retry-After header and convert it into seconds.

    Supports:
    1. Delay in seconds.
    2. HTTP-date format.

    Returns None if the header is missing or invalid.

    Args:
        response (requests.Response): _description_

    Returns:
        float | None: _description_
    """

    retry_after = response.headers.get("Retry-After")

    if not retry_after:
        return None

    # Case 1: Retry-After contains delay in seconds
    try:
        delay = int(retry_after)

        if delay < 0:
            return None

        return float(delay)

    except ValueError:
        pass

    # Case 2: Retry-After contains an HTTP date
    try:
        retry_datetime = parsedate_to_datetime(retry_after)

        if retry_datetime.tzinfo is None:
            retry_datetime = retry_datetime.replace(tzinfo=timezone.utc)

        current_datetime = datetime.now(timezone.utc)

        delay = (retry_datetime - current_datetime).total_seconds()

        return max(0.0, delay)

    except (TypeError, ValueError, OverflowError):
        return None




def get_json(
    session: requests.Session,
    url: str,
    params: dict,
    logger: logging.Logger,
    timeout: int = 20
) -> dict:
    """
    Send a GET request and return the response as a Python dictionary.

    Retries temporary connection errors and selected HTTP errors.

    Raises:
        requests.exceptions.RequestException: For HTTP and connection errors.
        ValueError: If the response cannot be decoded as JSON or not a JSON object.
    """

    total_attempts = MAX_RETRIES + 1
    for attempt in range(1, total_attempts +1):

        logger.info(
            "Sending GET request | Attempt: %s / %s | URL: %s | Parameters: %s",
            attempt,
            total_attempts,
            url,
            params
        )
        
        try:
    
            #Fetching products
            response = session.get(url, params=params,timeout=timeout)
        
            #Check HTTP response status code
            logger.info("Received HTTP response | Status code: %s", response.status_code)
            response.raise_for_status()

        except requests.exceptions.RequestException as error:
            # Determine whether the error is retryable or not
            is_retryable = isinstance(error, ( requests.exceptions.Timeout, requests.exceptions.ConnectionError))
            status_code = None

            if isinstance(error, requests.exceptions.HTTPError):
                error_response = error.response

                if error_response is not None:
                    status_code = error_response.status_code

                is_retryable = status_code in RETRYABLE_STATUS_CODES

            # Stop if the error is not retryable
            # or the maximum number of attempts has been reached
            if not is_retryable or attempt == total_attempts:
                logger.exception(
                    "Non-retryable HTTP error or retry limit reached | "
                    "Connection failed after all retry attempts | "
                    "HTTP Request failed | Retryable: %s | "
                    "Status code: %s | Attempt: %s/%s",
                    is_retryable,
                    status_code,
                    attempt,
                    total_attempts
                )
                raise


            retry_after_delay = None

            if isinstance(error, requests.exceptions.HTTPError):
                if error.response is not None:
                    retry_after_delay = get_retry_after_seconds(error.response)

            if retry_after_delay is not None:
                delay = retry_after_delay
                logger.info(
                    "Using server-provided Retry-After delay: %.2f seconds",
                    delay
                )

            else:
                delay =  calculate_retry_delay(attempt)
                logger.info(
                    "Retry-After unavailable or invalid. "
                    "Using exponential backoff with additive jitter: %.2f seconds",
                    delay
                )

            logger.warning(
                "Retryable request failure: (Status Code) --> %s | "
                "Retrying in %.2f seconds | Retry: %s/%s",
                status_code,
                delay,
                attempt,
                MAX_RETRIES
            )

            time.sleep(delay)
            continue            

        # Process JSON only after a successful HTTP response
        try:

            #Convert the JSON response into python objects
            data = response.json() #Parse JSON into a python dict (return the data that was red)
        
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object in the API response!")
        
        except requests.exceptions.RequestException:
            logger.exception("HTTP request failed.")
            raise
        except ValueError:
            logger.exception("Failed to process API JSON response.")
            raise

        logger.info("Successfully parsed JSON response.")
        return data

    raise RuntimeError("Unexpected retry loop termination.")

    

