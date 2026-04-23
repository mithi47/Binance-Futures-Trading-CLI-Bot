import os
from dotenv import load_dotenv

# Load environment variables from .env file into system environment
load_dotenv()


class Config:
    """
    Central configuration class for the trading bot.

    Responsible for:
    - Loading API credentials securely from environment variables
    - Defining default runtime and network settings
    - Managing retry and timeout behavior for API calls
    """

    # Binance API authentication credentials
    BINANCE_API_KEY = os.getenv("BINANCE_API_KEY")
    BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET")

    # Base URL for Binance API (defaults to futures testnet)
    BASE_URL = os.getenv("BASE_URL", "https://testnet.binancefuture.com")

    # -------- RUNTIME SETTINGS -------- #
    # Maximum time allowed for a single API request (in seconds)
    REQUEST_TIMEOUT = 5  # seconds

    # Maximum number of retry attempts for failed API requests
    MAX_RETRIES = 3


# -------- STARTUP VALIDATION -------- #
# Ensures critical configuration is available before application starts
if not Config.BINANCE_API_KEY or not Config.BINANCE_API_SECRET:
    raise ValueError("API keys not found. Please check your .env file.")