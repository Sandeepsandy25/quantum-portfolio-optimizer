import yfinance as yf
import pandas as pd
import os

# Create data folder if it doesn't exist
if not os.path.exists("data"):
    os.makedirs("data")

# Select Indian stocks
stocks = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS"]

# Download last 1 year data (IMPORTANT FIX)
data = yf.download(stocks, period="1y", auto_adjust=False)

# Take adjusted close prices
close_prices = data["Adj Close"]

# Save to CSV inside data folder
close_prices.to_csv("data/stock_prices.csv")

print("[OK] Data downloaded and CSV saved successfully!")
