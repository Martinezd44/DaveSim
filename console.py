from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm, FloatPrompt, IntPrompt
from options import Stock
from portfolio import Portfolio

class SimulatorUI:
    """
    Console-based UI for the options trading simulator.
    Handles user input, displays info, and runs the game loop.
    """
    def __init__(self):
        self.console = Console()  # Rich console for styled output
        self.stocks = {
            'TSLA': Stock('TSLA'),
            'SPY': Stock('SPY'),
            'NVDA': Stock('NVDA'),
            'AAPL': Stock('AAPL')
        }
        self.portfolio = Portfolio(initial_cash=10000)  # Start with $10k
        self.console.print("[bold green]Welcome to DaveSim: Options Trading Practice Game![/bold green]")
        self.console.print("Stocks: TSLA, SPY, NVDA, AAPL. Start with $10,000 virtual cash.")
        self.console.print("Goal: Grow your portfolio without going broke. Type 'help' for commands.")

    def run(self):
        """Main game loop: Process user commands until quit."""
        while True:
            command = Prompt.ask("\n[bold]Command[/bold] (buy/sell/advance/view/quit/help)").strip().lower()
            if command == 'quit':
                self._show_final_score()
                break
            elif command == 'help':
                self._show_help()
            elif command == 'view':
                self._view_summary()
            elif command == 'advance':
                days = IntPrompt.ask("Advance how many days?", default=1)
                for _ in range(days):
                    self.portfolio.advance_day()
                self.console.print(f"[yellow]Advanced {days} days.[/yellow]")
                self._view_summary()
            elif command == 'buy':
                self._buy_option()
            elif command == 'sell':
                self._sell_option()
            else:
                self.console.print("[red]Invalid command. Try 'help'.[/red]")

    def _show_help(self):
        """Display available commands."""
        help_text = """
[bold]Commands:[/bold]
- view: Show current prices, portfolio summary.
- buy: Buy an option.
- sell: Sell an open position.
- advance: Simulate forward in time (days).
- quit: End game and see score.
- help: This menu.
"""
        self.console.print(help_text)

    def _view_summary(self):
        """Display stock prices and portfolio details in tables."""
        # Stock prices table
        stock_table = Table(title="Current Stock Prices")
        stock_table.add_column("Symbol", style="cyan")
        stock_table.add_column("Price", style="green")
        stock_table.add_column("Volatility", style="magenta")
        for symbol, stock in self.stocks.items():
            stock_table.add_row(symbol, f"${stock.get_price():.2f}", f"{stock.volatility:.2%}")
        self.console.print(stock_table)

        # Portfolio summary
        self.console.print("\n[bold]Portfolio Summary:[/bold]")
        self.console.print(self.portfolio.summary())

    def _buy_option(self):
        """Prompt for buy details and execute."""
        symbol = Prompt.ask("Stock symbol (TSLA/SPY/NVDA/AAPL)").upper()
        if symbol not in self.stocks:
            self.console.print("[red]Invalid symbol.[/red]")
            return
        stock = self.stocks[symbol]
        
        option_type = Prompt.ask("Type (call/put)", choices=['call', 'put']).lower()
        strike = FloatPrompt.ask("Strike price")
        expiration = Prompt.ask("Expiration (YYYY-MM-DD)")
        quantity = IntPrompt.ask("Quantity (contracts)", default=1)
        
        result = self.portfolio.buy_option(stock, strike, expiration, option_type, quantity)
        self.console.print(f"[yellow]{result}[/yellow]")

    def _sell_option(self):
        """Prompt for sell index and execute."""
        if not self.portfolio.positions:
            self.console.print("[red]No positions to sell.[/red]")
            return
        self._view_summary()  # Show positions with indices
        index = IntPrompt.ask("Position index to sell")
        result = self.portfolio.sell_option(index)
        self.console.print(f"[yellow]{result}[/yellow]")

    def _show_final_score(self):
        """Calculate and show end-game score based on P&L."""
        final_value = self.portfolio.total_value()
        pnl = final_value - 10000  # From initial cash
        score = max(0, pnl / 100)  # Simple points: $100 profit = 1 point
        self.console.print("\n[bold magenta]Game Over![/bold magenta]")
        self.console.print(f"Final Portfolio Value: ${final_value:.2f}")
        self.console.print(f"Total P&L: ${pnl:.2f}")
        self.console.print(f"Score: {score:.0f} points (higher is better)")
        if pnl > 0:
            self.console.print("[green]Nice trading! Profit achieved.[/green]")
        elif pnl < 0:
            self.console.print("[red]Tough market—try again![/red]")
        else:
            self.console.print("[yellow]Broke even. Steady hand.[/yellow]")

# Entry point (add to main.py later)
if __name__ == "__main__":
    ui = SimulatorUI()
    ui.run()