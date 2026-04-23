from bot.exceptions import ValidationError, OrderExecutionError


# Allowed trading directions supported by the system
VALID_SIDES = ["BUY", "SELL"]

# Supported order execution types
VALID_ORDER_TYPES = ["MARKET", "LIMIT", "STOP"]


def validate_basic_input(symbol, side, order_type, quantity, price=None, stop_price=None):
    """
    Performs basic validation on user-provided order inputs.

    Ensures:
    - Required fields are present
    - Values are within allowed constraints
    - Order-specific rules are satisfied before execution
    """

    # Ensure order type is valid before proceeding
    if order_type not in VALID_ORDER_TYPES:
        raise OrderExecutionError("Invalid order type")

    # Symbol must be provided
    if not symbol:
        raise ValidationError("Symbol is required")

    # Validate trade direction
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side. Must be one of {VALID_SIDES}")

    # Redundant safety check for order type consistency
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(f"Invalid order type. Must be one of {VALID_ORDER_TYPES}")

    # Quantity must be positive
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0")

    # -------- LIMIT ORDER VALIDATION -------- #
    if order_type == "LIMIT":
        # Limit orders require a fixed price
        if price is None:
            raise ValidationError("Price is required for LIMIT orders")

    # -------- STOP ORDER VALIDATION -------- #
    if order_type == "STOP":
        # Stop orders require both trigger and limit prices
        if price is None or stop_price is None:
            raise ValidationError("STOP orders require both price and stop_price")

        # BUY STOP logic validation
        if side == "BUY":
            if stop_price <= price:
                raise ValidationError(
                    "For BUY STOP-LIMIT: stop_price must be greater than limit price"
                )

        # SELL STOP logic validation
        else:
            if stop_price >= price:
                raise ValidationError(
                    "For SELL STOP-LIMIT: stop_price must be less than limit price"
                )

    # Ensure price is positive if provided
    if price is not None and price <= 0:
        raise ValidationError("Price must be greater than 0")


def validate_against_exchange_rules(symbol, quantity, price, exchange_info):
    """
    Validates order parameters against Binance exchange trading rules.

    Checks:
    - Symbol validity
    - Lot size restrictions (minQty, stepSize)
    - Price constraints (minPrice, maxPrice, tickSize)
    """

    # Extract raw exchange data if wrapped in API response format
    if "data" in exchange_info:
        exchange_info = exchange_info["data"]

    # Retrieve all tradable symbols
    symbols = exchange_info.get("symbols", [])

    # Find matching symbol metadata
    symbol_info = next((s for s in symbols if s["symbol"] == symbol), None)

    # Symbol must exist in exchange
    if not symbol_info:
        raise ValidationError(f"Invalid symbol: {symbol}")

    # Convert filters into dictionary for easy lookup
    filters = {f["filterType"]: f for f in symbol_info["filters"]}

    # -------- LOT SIZE VALIDATION -------- #
    lot_size = filters.get("LOT_SIZE")
    if lot_size:
        min_qty = float(lot_size["minQty"])
        step_size = float(lot_size["stepSize"])

        # Ensure minimum quantity requirement
        if quantity < min_qty:
            raise ValidationError(
                f"Quantity {quantity} is below minimum {min_qty}"
            )

        # Ensure quantity respects step size increments
        if abs((quantity / step_size) - round(quantity / step_size)) > 1e-8:
            raise ValidationError(
                f"Quantity must follow step size {step_size}"
            )

    # -------- PRICE FILTER VALIDATION -------- #
    if price is not None:
        price_filter = filters.get("PRICE_FILTER")

        if price_filter:
            min_price = float(price_filter["minPrice"])
            tick_size = float(price_filter["tickSize"])
            max_price = float(price_filter["maxPrice"])

            # Ensure price is within allowed range
            if price < min_price:
                raise ValidationError(
                    f"Price {price} is below minimum {min_price}"
                )

            if price > max_price:
                raise ValidationError(
                    f"Price {price} exceeds maximum allowed {max_price}"
                )

            # Ensure price adheres to tick size precision rules
            if abs((price / tick_size) - round(price / tick_size)) > 1e-8:
                raise ValidationError(
                    f"Price must follow tick size {tick_size}"
                )