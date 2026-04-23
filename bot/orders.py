from bot.client import BinanceClient
from bot.validators import validate_basic_input, validate_against_exchange_rules
from bot.exceptions import OrderExecutionError, ValidationError
from bot.logging_config import logger

# Initialize shared Binance client instance
client = BinanceClient()


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    stop_price: float = None,
    dry_run: bool = False,
):
    """
    Main order execution function for placing futures trades on Binance.

    Responsibilities:
    - Validates input parameters
    - Checks exchange-specific trading rules
    - Calculates notional value risk check
    - Supports dry-run mode for testing
    - Handles LIMIT and STOP orders
    - Executes order via Binance API
    """

    try:
        # -------- VALIDATION -------- #
        # Fetch exchange rules and filters for validation checks
        exchange_info = client.get_exchange_info()

        # Basic input validation (format, missing fields, invalid values)
        validate_basic_input(symbol, side, order_type, quantity, price, stop_price)

        # Exchange-level validation (lot size, step size, precision rules)
        validate_against_exchange_rules(symbol, quantity, price, exchange_info)

        def validate_stop_order(side, stop_price, symbol_price):
            """
            Ensures stop order logic is correct relative to market price.

            BUY STOP: must be below market price
            SELL STOP: must be above market price
            """
            if side == "BUY" and stop_price >= symbol_price:
                raise OrderExecutionError(
                    "BUY STOP must be below current market price"
                )

            if side == "SELL" and stop_price <= symbol_price:
                raise OrderExecutionError(
                    "SELL STOP must be above current market price"
                )

        # -------- NOTIONAL CHECK -------- #
        # Ensure minimum trade value requirement is satisfied
        if price:
            notional = quantity * price
        else:
            # Fetch live market price if limit price is not provided
            ticker = client.client.futures_symbol_ticker(symbol=symbol)
            market_price = float(ticker["price"])
            notional = quantity * market_price

        # Enforce minimum order value constraint
        if notional < 5:
            raise OrderExecutionError(f"Order value too small (${notional:.2f}). Minimum is $5")

        # -------- DRY RUN -------- #
        # Simulate order without executing it on exchange
        if dry_run:
            logger.info("Dry run order", extra={"extra_data": {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity,
                "price": price,
                "stop_price": stop_price,
            }})

            return {
                "dry_run": True,
                "preview": {
                    "symbol": symbol,
                    "side": side,
                    "type": order_type,
                    "quantity": quantity,
                    "price": price,
                    "stop_price": stop_price,
                    "notional": notional
                }
            }

        # -------- PARAMS -------- #
        # Base order parameters for API request
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        # -------- LIMIT ORDER HANDLING -------- #
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good-Till-Cancelled order

        # -------- STOP ORDER HANDLING -------- #
        if order_type == "STOP":
            # Fetch current market price for validation
            ticker = client.client.futures_symbol_ticker(symbol=symbol)
            market_price = float(ticker["price"])

            if stop_price is None:
                raise OrderExecutionError("stop_price required")

            # -------- VALIDATION (CRITICAL FIX) -------- #
            # Ensure stop order is logically valid relative to market price
            if side == "BUY" and stop_price <= market_price:
                raise ValidationError(
                    f"BUY STOP must be ABOVE market price ({market_price})"
                )

            if side == "SELL" and stop_price >= market_price:
                raise ValidationError(
                    f"SELL STOP must be BELOW market price ({market_price})"
                )

            # Override parameters for Binance STOP_MARKET order type
            params = {
                "symbol": symbol,
                "side": side,
                "type": "STOP_MARKET",
                "quantity": quantity,
                "stopPrice": stop_price,
            }

        # -------- EXECUTE -------- #
        # Send order to Binance futures API
        result = client.place_futures_order(**params)

        response = result["data"]
        latency = result["latency_ms"]

        # Log successful order execution
        logger.info("Order executed", extra={"extra_data": response})

        return {
            "dry_run": False,
            "response": response,
            "latency": latency
        }

    except Exception as e:
        # Log and re-raise all execution failures as OrderExecutionError
        logger.error("Order execution failed", extra={"extra_data": {"error": str(e)}})
        raise OrderExecutionError(str(e))