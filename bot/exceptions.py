class ValidationError(Exception):
    """
    Exception raised when input validation fails.

    This is typically used for:
    - Invalid order parameters
    - Incorrect data formats
    - Business rule violations before execution
    """
    pass


class OrderExecutionError(Exception):
    """
    Exception raised when an order fails during execution.

    This is typically used for:
    - Failures from exchange/API during order placement
    - Partial or rejected orders
    - Runtime execution issues in trading workflow
    """
    pass