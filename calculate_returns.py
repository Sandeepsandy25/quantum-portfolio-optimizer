import pandas as pd
import os

# Load stock prices CSV
prices = pd.read_csv("data/stock_prices.csv", index_col="Date")

# Calculate daily returns
daily_returns = prices.pct_change().dropna()

# Save daily returns to CSV
daily_returns.to_csv("data/daily_returns.csv")

print("[OK] Daily returns calculated and saved successfully!")
