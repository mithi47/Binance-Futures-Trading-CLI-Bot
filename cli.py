import typer
from rich import print
from rich.table import Table
from rich.prompt import Confirm
from bot.client import BinanceClient
from bot.orders import place_order
from bot.exceptions import ValidationError, OrderExecutionError
from bot.ui import render_dashboard

# Initialize CLI application using Typer
app = typer.Typer()

# Shared Binance client instance (used for fallback queries like price fetch)
client = BinanceClient()


def main(
    symbol: str = typer.Option(..., "--symbol", "-s"),
    side: str = typer.Option(...),
    order_type: str = typer.Option(..., "--order-type"),
    quantity: float = typer.Option(..., "--quantity", "-q"),
    price: float = typer.Option(None, "--price"),
    stop_price: float = typer.Option(None, "--stop-price"),
    dry_run: bool = typer.Option(False, "--dry-run"),
    explain: bool = typer.Option(False, "--explain"),
    ui: bool = typer.Option(False, "--ui", help="Enable lightweight dashboard UI"),
):
    """
    Command-line entry point for placing a Binance futures order.

    Responsibilities:
    - Displays order summary
    - Optionally explains trade logic
    - Confirms execution from user
    - Executes or simulates order
    - Displays results in table or dashboard UI
    """

    try:
        response = None
        latency = 0
        preview = None

        # -------- ORDER SUMMARY -------- #
        # Display a structured summary before execution for user verification
        table = Table(title="Order Summary")
        table.add_column("Field")
        table.add_column("Value")

        table.add_row("Symbol", symbol)
        table.add_row("Side", side)
        table.add_row("Type", order_type)
        table.add_row("Quantity", str(quantity))
        table.add_row("Price", str(price))
        table.add_row("Stop Price", str(stop_price))
        table.add_row("Dry Run", str(dry_run))

        print(table)

        # -------- TRADE EXPLANATION -------- #
        # Provides human-readable explanation of trade behavior
        if explain:
            if order_type == "MARKET":
                print("[blue]Executes immediately at market price[/blue]")
            elif order_type == "LIMIT":
                direction = "≤" if side == "BUY" else "≥"
                print(f"[blue]Executes when price {direction} {price}[/blue]")
            elif order_type == "STOP":
                print("[blue]Triggers when stop price is hit[/blue]")

        # -------- USER CONFIRMATION -------- #
        # Require explicit confirmation before executing live trades
        if not dry_run:
            if not Confirm.ask("Place this order?", default=False):
                print("[yellow]Cancelled[/yellow]")
                raise typer.Exit()

        # -------- ORDER EXECUTION -------- #
        # Calls core trading engine to place order
        result = place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            dry_run=dry_run,
        )

        latency = result.get("latency", 0)
        print(f"[blue]⏱ API Latency: {latency} ms[/blue]")

        # -------- DRY RUN OUTPUT -------- #
        # Displays simulated order details without execution
        if result.get("dry_run"):
            preview = result.get("preview", {})

            table = Table(title="📊 Order Preview")
            table.add_column("Field")
            table.add_column("Value")

            table.add_row("Symbol", preview["symbol"])
            table.add_row("Side", preview["side"])
            table.add_row("Type", preview["type"])
            table.add_row("Quantity", str(preview["quantity"]))
            table.add_row("Price", str(preview["price"]))
            table.add_row("Notional", str(preview["notional"]))

            print(table)
            print("[yellow]DRY RUN - No order placed[/yellow]")

        # -------- LIVE ORDER RESULT -------- #
        else:
            response = result.get("response", {})

            table = Table(title="Order Result")
            table.add_column("Field")
            table.add_column("Value")

            table.add_row("Order ID", str(response.get("orderId")))
            table.add_row("Status", response.get("status"))
            table.add_row("Executed Qty", str(response.get("executedQty")))
            table.add_row("Avg Price", str(response.get("avgPrice")))

            print(table)
            print("[green]Order executed successfully[/green]")

        # -------- OPTIONAL UI DASHBOARD -------- #
        # Launch real-time dashboard if enabled
        if ui:
            render_dashboard(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                dry_run=dry_run,
                latency=latency,
                response=result.get("response", {}),
            )

    # -------- ERROR HANDLING -------- #
    except ValidationError as ve:
        # Handle input or rule validation issues
        print(f"[red]Validation Error:[/red] {ve}")

        # Provide market price suggestion if price-related error occurs
        if "Price" in str(ve):
            ticker = client.client.futures_symbol_ticker(symbol=symbol)
            print(f"[yellow]💡 Suggested price: {float(ticker['price'])}[/yellow]")

    except OrderExecutionError as oe:
        # Handle execution-level failures (exchange/API issues)
        print(f"[red]Execution Error:[/red] {oe}")

    except typer.Exit:
        # Graceful exit triggered by user cancellation
        return

    except Exception as e:
        # Catch-all for unexpected runtime errors
        print(f"[bold red]Unexpected Error:[/bold red] {e}")


# Entry point for CLI execution
if __name__ == "__main__":
    typer.run(main)