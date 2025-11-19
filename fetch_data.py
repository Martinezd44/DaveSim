import os
import pandas as pd
from polygon import RESTClient
from datetime import datetime, timedelta

# Use your provided API key
client = RESTClient(api_key="YwwS18CjRzESxE_qoSAE94IeaIu49uWv")

def fetch_stock_data(symbol, start_date, end_date):
    """Fetch historical daily stock data."""
    aggregates = client.get_aggs(
        symbol,
        1,
        "day",
        start_date.strftime("%Y-%m-%d"),
        end_date.strftime("%Y-%m-%d")
    )
    data = [{
        'date': datetime.fromtimestamp(agg.timestamp / 1000).date(),
        'open': agg.open,
        'high': agg.high,
        'low': agg.low,
        'close': agg.close,
        'volume': agg.volume
    } for agg in aggregates]
    return pd.DataFrame(data)

def fetch_options_chain(symbol, date):
    """Fetch options chain for a specific date."""
    options = client.list_options_contracts(
        underlying_ticker=symbol,
        expiration_date=date.strftime("%Y-%m-%d"),
        limit=1000
    )
    chain = []
    for opt in options:
        chain.append({
            'expiration': opt.expiration_date,
            'strike': opt.strike_price,
            'type': opt.contract_type,
            'implied_vol': None  # We'll calculate later if needed
        })
    return pd.DataFrame(chain)

def save_data(symbols, start_date, end_date):
    """Fetch and save data for all symbols."""
    os.makedirs('data', exist_ok=True)
    for symbol in symbols:
        stock_df = fetch_stock_data(symbol, start_date, end_date)
        stock_df.to_csv(f'data/{symbol}_stock.csv', index=False)
        
        # Fetch sample options for the last expiration in range
        exp_date = end_date - timedelta(days=1)  # Approximate recent expiration
        options_df = fetch_options_chain(symbol, exp_date)
        options_df.to_csv(f'data/{symbol}_options.csv', index=False)
    print("Data fetched and saved.")

# Example usage (run this to populate data)
if __name__ == "__main__":
    symbols = ['TSLA', 'SPY', 'NVDA', 'AAPL']
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    save_data(symbols, start_date, end_date)