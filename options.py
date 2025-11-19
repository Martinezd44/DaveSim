import numpy as np
import pandas as pd
from scipy.stats import norm
from datetime import datetime, timedelta

class Stock:
    def __init__(self, symbol):
        self.symbol = symbol
        self.data = pd.read_csv(f'data/{symbol}_stock.csv', parse_dates=['date'])
        self.data.set_index('date', inplace=True)
        self.current_date = self.data.index.min()
        self.current_price = self.data.loc[self.current_date, 'close']
        self.volatility = self._calculate_volatility()

    def _calculate_volatility(self):
        """Annualized volatility from historical returns."""
        returns = np.log(self.data['close'] / self.data['close'].shift(1))
        return returns.std() * np.sqrt(252)  # 252 trading days/year

    def advance_day(self):
        """Simulate next day's price using GBM."""
        self.current_date += timedelta(days=1)
        if self.current_date in self.data.index:
            self.current_price = self.data.loc[self.current_date, 'close']
        else:
            # Simulate if beyond historical data
            dt = 1/252  # One day
            drift = 0  # Assume no drift for simplicity; can add mu later
            shock = np.random.normal(0, 1) * self.volatility * np.sqrt(dt)
            self.current_price *= np.exp(drift + shock)

    def get_price(self):
        return self.current_price

class OptionPosition:
    def __init__(self, stock, strike, expiration, option_type='call', quantity=1):
        self.stock = stock
        self.strike = strike
        self.expiration = datetime.strptime(expiration, '%Y-%m-%d')
        self.option_type = option_type.lower()
        self.quantity = quantity
        self.purchase_price = self.price()  # Premium at purchase

    def time_to_expiry(self):
        days_left = (self.expiration - datetime.now()).days
        return max(days_left / 365, 0)  # Years

    def price(self, r=0.05):  # Risk-free rate
        """Black-Scholes price."""
        S = self.stock.get_price()
        K = self.strike
        T = self.time_to_expiry()
        sigma = self.stock.volatility
        if T == 0:
            if self.option_type == 'call':
                return max(S - K, 0)
            return max(K - S, 0)
        
        d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
        d2 = d1 - sigma * np.sqrt(T)
        
        if self.option_type == 'call':
            return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
        return K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)

    def delta(self):
        """Approximate delta for risk."""
        S = self.stock.get_price()
        K = self.strike
        T = self.time_to_expiry()
        sigma = self.stock.volatility
        r = 0.05
        d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
        return norm.cdf(d1) if self.option_type == 'call' else -norm.cdf(-d1)

    def value(self):
        return self.quantity * self.price()

    def pnl(self):
        return self.value() - self.quantity * self.purchase_price