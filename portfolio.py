import random  # For random market events
from options import Stock, OptionPosition
import numpy as np

class Portfolio:
    """
    Manages a collection of option positions and cash balance.
    Acts as the player's "account" in the simulator game.
    Tracks trades, P&L, and risk metrics.
    """
    def __init__(self, initial_cash=10000):
        """
        Initialize portfolio with starting cash.
        
        Args:
            initial_cash (float): Starting virtual balance (default $10k).
        """
        self.cash = initial_cash
        self.positions = []  # List of OptionPosition objects
        self.trade_history = []  # Log trades for review/scoring

    def buy_option(self, stock, strike, expiration, option_type='call', quantity=1):
        """
        Buy an option position if affordable.
        
        Creates an OptionPosition, deducts premium from cash.
        Adds to positions and logs the trade.
        
        Args:
            stock (Stock): Underlying stock.
            strike (float): Strike price.
            expiration (str): 'YYYY-MM-DD'.
            option_type (str): 'call' or 'put'.
            quantity (int): Number of contracts.
        
        Returns:
            str: Success message or error.
        """
        option = OptionPosition(stock, strike, expiration, option_type, quantity)
        cost = option.quantity * option.purchase_price * 100  # Per contract (100 shares)
        if self.cash < cost:
            return "Insufficient funds to buy."
        self.cash -= cost
        self.positions.append(option)
        self.trade_history.append(f"Bought {quantity} {option_type} {stock.symbol} @ {strike} exp {expiration} for ${cost:.2f}")
        return "Buy successful."

    def sell_option(self, position_index):
        """
        Sell (close) an existing position.
        
        Adds current value back to cash (minus any fees; simplified to none).
        Removes from positions and logs.
        
        Args:
            position_index (int): Index of position in self.positions.
        
        Returns:
            str: Success message or error.
        """
        if position_index < 0 or position_index >= len(self.positions):
            return "Invalid position index."
        option = self.positions.pop(position_index)
        proceeds = option.value() * 100  # Sell at current price (per contract)
        self.cash += proceeds
        pnl = option.pnl() * 100  # Scaled P&L for log
        self.trade_history.append(f"Sold {option.quantity} {option.option_type} {option.stock.symbol} @ {option.strike} for ${proceeds:.2f} (P&L: ${pnl:.2f})")
        return "Sell successful."

    def advance_day(self):
        """
        Advance all underlying stocks by one day and handle expirations.
        
        Calls advance_day on each unique stock.
        Expires worthless options (sets value to intrinsic), removes expired.
        Includes random market events for realism.
        """
        # Get unique stocks to avoid duplicate advances
        unique_stocks = {pos.stock for pos in self.positions}
        for stock in unique_stocks:
            stock.advance_day()
        
        # Random market event (10% chance)
        if random.random() < 0.1:
            for stock in unique_stocks:
                stock.current_price *= random.uniform(0.9, 1.1)  # +/-10% shock
            self.trade_history.append("Market event: Volatility spike!")
        
        # Check for expirations
        expired = []
        for i, pos in enumerate(self.positions):
            if pos.time_to_expiry() == 0:
                # Realize intrinsic value (if any) to cash
                intrinsic = pos.price() * pos.quantity * 100  # At expiry
                self.cash += intrinsic
                expired.append(i)
                self.trade_history.append(f"Expired {pos.quantity} {pos.option_type} {pos.stock.symbol} @ {pos.strike} (Value: ${intrinsic:.2f})")
        
        # Remove expired positions (reverse to avoid index shifts)
        for i in sorted(expired, reverse=True):
            del self.positions[i]

    def total_value(self):
        """
        Calculate total portfolio value (cash + positions).
        
        Returns:
            float: Total equity.
        """
        positions_value = sum(pos.value() * 100 for pos in self.positions)  # Scaled
        return self.cash + positions_value

    def total_pnl(self):
        """
        Calculate overall P&L from all positions (open + history).
        
        For simplicity, sums current positions' P&L; could parse history for closed.
        
        Returns:
            float: Total P&L (scaled).
        """
        return sum(pos.pnl() * 100 for pos in self.positions)  # Open only; extend as needed

    def total_delta(self):
        """
        Calculate net delta exposure (risk to stock moves).
        
        Returns:
            float: Summed delta across positions (scaled by quantity/shares).
        """
        return sum(pos.delta() * pos.quantity * 100 for pos in self.positions)

    def summary(self):
        """
        Get a printable summary of portfolio.
        
        Returns:
            str: Formatted string for UI display.
        """
        lines = [
            f"Cash: ${self.cash:.2f}",
            f"Total Value: ${self.total_value():.2f}",
            f"Total P&L: ${self.total_pnl():.2f}",
            f"Net Delta: {self.total_delta():.2f}",
            "Positions:"
        ]
        for i, pos in enumerate(self.positions):
            lines.append(f"[{i}] {pos.quantity} {pos.option_type.upper()} {pos.stock.symbol} Strike:{pos.strike} Exp:{pos.expiration.date()} Value:${pos.value()*100:.2f} P&L:${pos.pnl()*100:.2f}")
        return "\n".join(lines)