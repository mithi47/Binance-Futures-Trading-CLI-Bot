import logging
import os
import json
from datetime import datetime

# Base directory of the project (two levels up from this file)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Directory where all log files will be stored
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Current date used for daily log file rotation
DATE_STR = datetime.now().strftime("%Y%m%d")

# File path for general application logs
GENERAL_LOG_FILE = os.path.join(LOG_DIR, f"trading_bot_{DATE_STR}.log")

# File path for error-specific logs
ERROR_LOG_FILE = os.path.join(LOG_DIR, f"errors_{DATE_STR}.log")


class JsonFormatter(logging.Formatter):
    """
    Custom logging formatter that outputs logs in structured JSON format.

    This ensures logs are machine-readable and easier to analyze
    in logging systems or dashboards.
    """

    def format(self, record):
        # Base log structure
        log_record = {
            "timestamp": self.formatTime(record, "%Y-%m-%d %H:%M:%S"),
            "level": record.levelname,
            "message": record.getMessage(),
        }

        # Attach additional structured data if provided
        if hasattr(record, "extra_data"):
            log_record.update(record.extra_data)

        return json.dumps(log_record)


def setup_logger():
    """
    Configures and returns the main application logger.

    Features:
    - JSON file logging for all logs
    - Separate error-only log file
    - Console logging for real-time monitoring
    - Prevents duplicate handler attachment
    """

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.INFO)

    # Prevent duplicate handler registration on re-imports
    if logger.handlers:
        return logger

    # -------- JSON File Handler (ALL logs) --------
    # Stores structured logs for full system tracking
    json_handler = logging.FileHandler(GENERAL_LOG_FILE)
    json_handler.setLevel(logging.INFO)
    json_handler.setFormatter(JsonFormatter())

    # -------- Error File Handler --------
    # Stores only error-level logs for debugging failures
    error_handler = logging.FileHandler(ERROR_LOG_FILE)
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(JsonFormatter())

    # -------- Console Handler (Readable Output) --------
    # Provides human-readable logs for development and monitoring
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    console_formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s - %(message)s"
    )
    console_handler.setFormatter(console_formatter)

    # Register all handlers to logger
    logger.addHandler(json_handler)
    logger.addHandler(error_handler)
    logger.addHandler(console_handler)

    return logger


# Global logger instance used across the application
logger = setup_logger()