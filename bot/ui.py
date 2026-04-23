from rich.console import Console
from rich.table import Table
from datetime import datetime

# Rich console instance for rendering formatted terminal output
console = Console()


def render_dashboard(symbol, side, order_type, quantity, price, dry_run, latency=None, response=None):
    """
    Renders a real-time trading dashboard in the terminal.

    Displays key trade execution details such as:
    - Order parameters (symbol, side, type, quantity, price)
    - Execution mode (dry run or live)
    - API latency (if available)
    - Order response details (if available)

    Uses Rich library for enhanced CLI visualization.
    """

    # Create a structured table for displaying trading metrics
    table = Table(title="📊 Trading Bot Dashboard")

    # Define table columns with styling
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="magenta")

    # -------- BASIC ORDER INFO -------- #
    table.add_row("Time", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    table.add_row("Symbol", symbol)
    table.add_row("Side", side)
    table.add_row("Order Type", order_type)
    table.add_row("Quantity", str(quantity))
    table.add_row("Price", str(price))

    # Display execution mode clearly for safety tracking
    table.add_row("Mode", "DRY RUN" if dry_run else "LIVE")

    # -------- PERFORMANCE METRICS -------- #
    # Include API latency if available
    if latency:
        table.add_row("Latency (ms)", str(latency))

    # -------- ORDER RESPONSE DETAILS -------- #
    # Display exchange response data if order was executed
    if response:
        table.add_row("Order ID", str(response.get("orderId", "N/A")))
        table.add_row("Status", str(response.get("status", "N/A")))

    # Render final dashboard to console
    console.print(table)