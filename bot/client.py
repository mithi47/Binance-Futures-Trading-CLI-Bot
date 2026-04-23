import time
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from config import Config
from bot.logging_config import logger


class BinanceClient:
    """
    BinanceClient acts as a wrapper around Binance API client.
    It provides retry logic, logging, and standardized response handling
    for safer and more reliable API interactions.
    """

    def __init__(self):
        """
        Initialize Binance Client using API credentials from Config.
        Testnet is enabled for safe development and testing.
        """
        self.client = Client(
            Config.BINANCE_API_KEY,
            Config.BINANCE_API_SECRET,
            testnet=True
        )

    def _retry_request(self, func, *args, **kwargs):
        """
        Internal helper method to execute Binance API requests with:
        - Retry mechanism
        - Exponential backoff
        - Latency tracking
        - Structured logging

        Args:
            func: Binance client function to execute
            *args: positional arguments for the function
            **kwargs: keyword arguments for the function

        Returns:
            dict: Contains API response data and latency in milliseconds
        """
        retries = Config.MAX_RETRIES

        for attempt in range(retries):
            try:
                # Start timing the API request
                start_time = time.time()

                # Execute API call
                response = func(*args, **kwargs)

                # Calculate request latency
                latency = (time.time() - start_time) * 1000

                # Log successful API call with performance metrics
                logger.info(
                    "API call success",
                    extra={
                        "extra_data": {
                            "latency_ms": round(latency, 2),
                            "attempt": attempt + 1
                        }
                    }
                )

                # Standardized response format
                return {
                    "data": response,
                    "latency_ms": round(latency, 2)
                }

            except (BinanceAPIException, BinanceRequestException) as e:
                # Handle known Binance-related API errors
                logger.error(
                    "API error",
                    extra={
                        "extra_data": {
                            "error": str(e),
                            "attempt": attempt + 1
                        }
                    }
                )

                # Retry with exponential backoff if attempts remain
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    raise

            except Exception as e:
                # Handle unexpected system or runtime errors
                logger.error(
                    "Unexpected error",
                    extra={
                        "extra_data": {
                            "error": str(e)
                        }
                    }
                )
                raise

    # -------- PUBLIC METHODS -------- #

    def place_futures_order(self, **params):
        """
        Places a futures order on Binance.

        This method acts as a safe wrapper over Binance futures order API,
        adding logging and retry protection.

        Args:
            **params: Order parameters (symbol, side, quantity, etc.)

        Returns:
            dict: API response with order result and latency
        """
        logger.info(
            "Placing futures order",
            extra={"extra_data": params}
        )

        return self._retry_request(
            self.client.futures_create_order,
            **params
        )

    def get_exchange_info(self):
        """
        Fetches Binance futures exchange information.

        This is typically used for:
        - Symbol validation
        - Market rules and filters
        - Trading constraints

        Returns:
            dict: Exchange information response with latency tracking
        """
        return self._retry_request(
            self.client.futures_exchange_info
        )