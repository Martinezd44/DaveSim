import os
from datetime import datetime, timedelta
import pandas as pd
from polygon import RESTClient
from fetch_data import save_data
from console import SimulatorUI


def main():
    # Check if data exists; fetch if not (efficient: only once)
    symbols = ['TSLA', 'SPY', 'NVDA', 'AAPL']
    if not all(os.path.exists(f"data/{sym}_stock.csv") for sym in symbols):
        print("Fetching data...")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
        save_data(symbols, start_date, end_date)

    # Launch the simulator
    ui = SimulatorUI()
    ui.run()


if __name__ == "__main__":
    main()