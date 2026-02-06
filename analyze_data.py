# analyze_data.py
import pandas as pd
import numpy as np

print("=" * 60)
print("ANALYZE FINANCIAL DATA")
print("=" * 60)

try:
    # Load daily returns
    daily_returns = pd.read_csv("data/daily_returns.csv", index_col="Date")
    
    # Calculate mean returns (expected returns)
    mean_returns = pd.DataFrame(daily_returns.mean(), columns=["Expected Return"])
    
    # Calculate covariance matrix
    cov_matrix = daily_returns.cov()
    
    # Save results
    mean_returns.to_csv("data/mean_returns.csv")
    cov_matrix.to_csv("data/cov_matrix.csv")
    
    print("[OK] Mean returns and covariance matrix saved successfully!")
    print(f"Number of stocks: {len(mean_returns)}")
    print(f"Mean returns range: {mean_returns['Expected Return'].min():.6f} to {mean_returns['Expected Return'].max():.6f}")
    print(f"Covariance matrix shape: {cov_matrix.shape}")
    
    # Show sample data
    print("\nTop 5 stocks by expected return:")
    print(mean_returns.sort_values("Expected Return", ascending=False).head())
    
except FileNotFoundError as e:
    print(f"ERROR: {e}")
    print("Run calculate_returns.py first.")
except Exception as e:
    print(f"ERROR: {e}")