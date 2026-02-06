# investment_bot.py - Quantum-Aware Investment Simulation
# Simulates trading with quantum-optimized portfolios

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

print("=" * 60)
print("INVESTMENT BOT SIMULATION")
print("=" * 60)

try:
    # Load data
    prices = pd.read_csv("data/stock_prices.csv", index_col="Date")
    returns = pd.read_csv("data/daily_returns.csv", index_col="Date")
    
    print(f"Data loaded: {returns.shape[0]} days, {returns.shape[1]} stocks")
    
    # Try to load quantum results
    try:
        # Try to load quantum results from multiple possible files
        quantum_success = False
        quantum_advantage = False
        method = "Classical"
        
        # Option 1: Check quantum_results.json (from quantum portfolio optimization)
        try:
            with open('data/quantum_results.json', 'r', encoding='utf-8') as f:
                quantum_data = json.load(f)
            
            # Check if this is a proper quantum results file
            if 'stocks' in quantum_data:
                # This is from qaoa_portfolio.py
                portfolio = quantum_data.get('stocks', ["HDFCBANK.NS", "RELIANCE.NS"])
                method = "Quantum QAOA"
                quantum_success = True
                print(f"[OK] Loaded quantum results from QAOA optimization")
            else:
                # This might be a different format
                portfolio = quantum_data.get('selected_stocks', ["HDFCBANK.NS", "RELIANCE.NS"])
                method = quantum_data.get('method', 'Quantum')
                quantum_success = quantum_data.get('quantum_success', False)
                quantum_advantage = quantum_data.get('comparison') == 'quantum_better'
        except FileNotFoundError:
            # File doesn't exist
            portfolio = ["HDFCBANK.NS", "RELIANCE.NS"]
            method = "Default (No quantum results)"
        except json.JSONDecodeError:
            print("[WARNING] Quantum results file corrupted, using default portfolio")
            portfolio = ["HDFCBANK.NS", "RELIANCE.NS"]
            method = "Default (Corrupted quantum data)"
        
    except Exception as e:
        print(f"[WARNING] Error loading quantum results: {e}")
        portfolio = ["HDFCBANK.NS", "RELIANCE.NS"]
        method = "Fallback"
    
    # Validate portfolio - ensure stocks exist in data
    valid_portfolio = []
    for stock in portfolio:
        if stock in returns.columns:
            valid_portfolio.append(stock)
        else:
            print(f"[WARNING] Stock {stock} not found in data, removing from portfolio")
    
    if not valid_portfolio:
        print("[ERROR] No valid stocks in portfolio. Using default stocks.")
        valid_portfolio = ["HDFCBANK.NS", "RELIANCE.NS"]
        method = "Default (No valid stocks)"
    
    portfolio = valid_portfolio
    print(f"[OK] Final portfolio: {portfolio}")
    print(f"   Method: {method}")
    print(f"   Quantum Success: {'Yes' if quantum_success else 'No'}")
    
    # Initial investment
    initial_capital = 100000
    portfolio_value = initial_capital
    
    # Bot parameters - dynamic based on quantum success
    if quantum_success:
        # More aggressive parameters for successful quantum
        stop_loss = -0.02  # -2% (tighter)
        take_profit = 0.08  # +8% (higher)
        risk_factor = "Quantum-Optimized"
    else:
        # Conservative parameters for classical/fallback
        stop_loss = -0.03  # -3%
        take_profit = 0.05  # +5%
        risk_factor = "Classical"
    
    print(f"\n[PARAMETERS] Simulation Parameters:")
    print(f"  Initial Capital: Rs. {initial_capital:,}")
    print(f"  Stop Loss: {stop_loss*100}%")
    print(f"  Take Profit: {take_profit*100}%")
    print(f"  Risk Profile: {risk_factor}")
    print(f"  Method: {method}")
    print("-" * 60)
    
    # Track performance
    portfolio_history = []
    trades = []
    
    # Initialize holdings dictionary
    holdings = {}
    for stock in portfolio:
        holdings[stock] = {'shares': 0, 'avg_price': 0}
    
    # Initialize portfolio with equal allocation (using first available price)
    # Make sure we have prices for the first day
    if len(prices) > 0:
        capital_per_stock = initial_capital / len(portfolio)
        for stock in portfolio:
            if stock in prices.columns:
                try:
                    current_price = float(prices[stock].iloc[0])
                    if current_price > 0:
                        shares = capital_per_stock / current_price
                        holdings[stock]['shares'] = shares
                        holdings[stock]['avg_price'] = current_price
                    else:
                        print(f"[WARNING] Invalid price for {stock}: {current_price}")
                except (ValueError, IndexError):
                    print(f"[WARNING] Could not get price for {stock}")
    
    print(f"\n[HOLDINGS] Initial Holdings:")
    holdings_found = False
    for stock in portfolio:
        if holdings[stock]['shares'] > 0:
            try:
                current_price = float(prices[stock].iloc[0]) if len(prices) > 0 else holdings[stock]['avg_price']
                value = holdings[stock]['shares'] * current_price
                print(f"  {stock}: {holdings[stock]['shares']:.2f} shares (Rs.{value:,.2f})")
                holdings_found = True
            except:
                pass
    
    if not holdings_found:
        print("  No initial holdings could be established (price data issue)")
        # Initialize with small default holdings
        for stock in portfolio:
            if stock in prices.columns and len(prices) > 0:
                try:
                    current_price = float(prices[stock].iloc[0])
                    shares = 10  # Default small holding
                    holdings[stock]['shares'] = shares
                    holdings[stock]['avg_price'] = current_price
                    print(f"  {stock}: {shares} shares (default)")
                except:
                    pass
    
    # Simulate trading
    days_to_simulate = min(60, len(returns) - 1, len(prices) - 1)  # Simulate up to 60 days
    
    if days_to_simulate <= 0:
        print("[ERROR] Not enough data for simulation. Need at least 2 days of data.")
        print(f"   Returns data: {len(returns)} days")
        print(f"   Prices data: {len(prices)} days")
        days_to_simulate = 0
    
    print(f"\n[SIMULATION] Simulating {days_to_simulate} days of trading...")
    
    for i in range(days_to_simulate):
        try:
            date = returns.index[i + 1]
            daily_pnl = 0
            day_trades = []
            
            for stock in portfolio[:]:  # Copy list for safe iteration
                if stock not in returns.columns or stock not in prices.columns:
                    continue
                    
                # Get daily return
                if date in returns.index:
                    try:
                        r = float(returns.loc[date, stock])
                    except:
                        r = 0
                else:
                    r = 0
                
                # Get current price
                if date in prices.index:
                    try:
                        current_price = float(prices.loc[date, stock])
                    except:
                        # If price not available for this date, use last known price
                        current_price = holdings[stock]['avg_price']
                else:
                    current_price = holdings[stock]['avg_price']
                
                # Calculate position value
                if holdings[stock]['shares'] > 0 and holdings[stock]['avg_price'] > 0:
                    position_value = holdings[stock]['shares'] * current_price
                    
                    # Calculate unrealized P&L
                    cost_basis = holdings[stock]['shares'] * holdings[stock]['avg_price']
                    unrealized_pnl_pct = (position_value - cost_basis) / cost_basis if cost_basis > 0 else 0
                    
                    # Check exit conditions
                    exit_reason = None
                    
                    if unrealized_pnl_pct <= stop_loss:
                        exit_reason = f"Stop Loss: {unrealized_pnl_pct:.2%}"
                    elif unrealized_pnl_pct >= take_profit:
                        exit_reason = f"Take Profit: {unrealized_pnl_pct:.2%}"
                    
                    # Also check daily return for quick exits
                    if r <= stop_loss * 2:  # More sensitive daily stop
                        exit_reason = f"Daily Crash: {r:.2%}"
                    
                    if exit_reason:
                        # Exit position
                        day_trades.append(f"SELL {stock} ({exit_reason})")
                        daily_pnl += position_value - cost_basis
                        holdings[stock]['shares'] = 0
                        if stock in portfolio:
                            portfolio.remove(stock)
                        print(f"    {date}: Sold {stock} - {exit_reason}")
                    else:
                        # Hold position, track daily P&L
                        try:
                            # Get previous day's price for P&L calculation
                            if i > 0 and returns.index[i] in prices.index:
                                prev_price = float(prices.loc[returns.index[i], stock])
                            else:
                                prev_price = holdings[stock]['avg_price']
                            
                            daily_pnl += holdings[stock]['shares'] * (current_price - prev_price)
                        except:
                            pass
            
            # Update portfolio value
            portfolio_value += daily_pnl
            
            # Record history
            portfolio_history.append({
                'Date': str(date),
                'Value': float(portfolio_value),
                'Stocks_held': len(portfolio),
                'Daily_PnL': float(daily_pnl)
            })
            
            # Record trades
            if day_trades:
                trades.extend([(str(date), trade) for trade in day_trades])
            
            # Stop if no stocks left
            if not portfolio:
                print(f"\n{date}: All stocks exited. Simulation stopped.")
                break
            
            # Progress indicator
            if (i + 1) % 10 == 0 or i == days_to_simulate - 1:
                print(f"  Day {i + 1}/{days_to_simulate}: Portfolio Value: Rs.{portfolio_value:,.2f} ({len(portfolio)} stocks held)")
                
        except Exception as e:
            print(f"  Error on day {i}: {e}")
            continue
    
    # Calculate final metrics
    print("\n" + "=" * 60)
    print("SIMULATION RESULTS")
    print("=" * 60)
    
    if portfolio_history:
        final_value = portfolio_history[-1]['Value']
    else:
        final_value = initial_capital
    
    profit_loss = final_value - initial_capital
    return_pct = (profit_loss / initial_capital) * 100 if initial_capital > 0 else 0
    
    # Calculate additional metrics if we have history
    if len(portfolio_history) > 1:
        values = [day['Value'] for day in portfolio_history]
        returns_series = pd.Series(values).pct_change().dropna()
        
        # Risk metrics
        if not returns_series.empty:
            volatility = returns_series.std() * np.sqrt(252) * 100
            if returns_series.std() > 0:
                sharpe_ratio = (returns_series.mean() * 252) / (returns_series.std() * np.sqrt(252))
            else:
                sharpe_ratio = 0
            
            # Maximum drawdown
            cumulative = (1 + returns_series).cumprod()
            running_max = cumulative.expanding().max()
            drawdown = (cumulative - running_max) / running_max
            max_drawdown = drawdown.min() * 100 if not drawdown.empty else 0
            
            # Win rate
            winning_days = sum(1 for day in portfolio_history if day['Daily_PnL'] > 0)
            total_days = len(portfolio_history)
            win_rate = (winning_days / total_days * 100) if total_days > 0 else 0
            
            print(f"Initial Capital:      Rs. {initial_capital:,.2f}")
            print(f"Final Value:          Rs. {final_value:,.2f}")
            print(f"Profit/Loss:          Rs. {profit_loss:+,.2f}")
            print(f"Total Return:         {return_pct:+.2f}%")
            print(f"Annual Volatility:    {volatility:.2f}%")
            print(f"Sharpe Ratio:         {sharpe_ratio:.2f}")
            print(f"Maximum Drawdown:     {max_drawdown:.2f}%")
            print(f"Win Rate:             {win_rate:.1f}% ({winning_days}/{total_days} days)")
            print(f"Trading Days:         {total_days}")
            
            # Theoretical classical performance (simple buy & hold)
            if valid_portfolio and len(prices) > days_to_simulate:
                try:
                    bh_final_value = initial_capital
                    stocks_in_bh = 0
                    
                    for stock in valid_portfolio:
                        if stock in prices.columns:
                            try:
                                start_price = float(prices[stock].iloc[0])
                                end_idx = min(days_to_simulate, len(prices)-1)
                                end_price = float(prices[stock].iloc[end_idx])
                                
                                if start_price > 0 and end_price > 0:
                                    stock_return = end_price / start_price
                                    bh_final_value *= stock_return
                                    stocks_in_bh += 1
                            except:
                                continue
                    
                    if stocks_in_bh > 0:
                        bh_final_value = initial_capital * (bh_final_value / initial_capital) ** (1/stocks_in_bh)
                        bh_return = (bh_final_value - initial_capital) / initial_capital * 100
                        print(f"\n[COMPARISON] Buy & Hold Comparison:")
                        print(f"  Buy & Hold Return: {bh_return:+.2f}%")
                        print(f"  Bot vs B&H:        {return_pct - bh_return:+.2f}% difference")
                        
                        if return_pct > bh_return:
                            print(f"  [SUCCESS] Trading Bot outperformed Buy & Hold!")
                        else:
                            print(f"  [WARNING] Buy & Hold strategy performed better")
                except Exception as e:
                    print(f"  Could not calculate Buy & Hold comparison: {e}")
        
        else:
            print(f"Initial Capital:  Rs. {initial_capital:,.2f}")
            print(f"Final Value:      Rs. {final_value:,.2f}")
            print(f"Profit/Loss:      Rs. {profit_loss:+,.2f}")
            print(f"Return:           {return_pct:+.2f}%")
            print("Note: Not enough data for advanced metrics")
    
    else:
        print(f"Initial Capital:  Rs. {initial_capital:,.2f}")
        print(f"Final Value:      Rs. {final_value:,.2f}")
        print(f"Profit/Loss:      Rs. {profit_loss:+,.2f}")
        print(f"Return:           {return_pct:+.2f}%")
        print("Note: No trading history available")
    
    # Show trades
    if trades:
        print(f"\n[TRADES] Trades executed: {len(trades)}")
        for date, trade in trades[:8]:  # Show first 8 trades
            print(f"  {date}: {trade}")
        if len(trades) > 8:
            print(f"  ... and {len(trades)-8} more trades")
    else:
        print(f"\n[NO_TRADES] No trades executed (all positions held)")
    
    # Final holdings
    print(f"\n[HOLDINGS] Final Holdings:")
    total_holdings_value = 0
    holdings_found = False
    
    for stock in holdings:
        if holdings[stock]['shares'] > 0:
            try:
                if stock in prices.columns and len(prices) > 0:
                    current_price = float(prices[stock].iloc[-1])
                    value = holdings[stock]['shares'] * current_price
                    cost = holdings[stock]['shares'] * holdings[stock]['avg_price']
                    pnl = value - cost
                    pnl_pct = (pnl / cost * 100) if cost > 0 else 0
                    total_holdings_value += value
                    print(f"  {stock}: {holdings[stock]['shares']:.2f} shares, "
                          f"Value: Rs.{value:,.2f}, P&L: Rs.{pnl:+,.2f} ({pnl_pct:+.2f}%)")
                    holdings_found = True
            except:
                pass
    
    if holdings_found and total_holdings_value > 0:
        print(f"  Total Holdings Value: Rs.{total_holdings_value:,.2f}")
        print(f"  Cash: Rs.{portfolio_value - total_holdings_value:,.2f}")
    elif not holdings_found:
        print("  No holdings remaining")
    
    # Save comprehensive results
    results = {
        'initial_capital': float(initial_capital),
        'final_value': float(final_value),
        'profit_loss': float(profit_loss),
        'return_percentage': float(return_pct),
        'trades_count': len(trades),
        'stocks_used': valid_portfolio,
        'method': method,
        'quantum_success': quantum_success,
        'simulation_days': len(portfolio_history) if portfolio_history else 0,
        'timestamp': datetime.now().isoformat(),
        'portfolio_history': portfolio_history,
        'trades': [{'date': date, 'action': trade} for date, trade in trades]
    }
    
    # Add metrics if calculated
    if len(portfolio_history) > 1:
        values = [day['Value'] for day in portfolio_history]
        returns_series = pd.Series(values).pct_change().dropna()
        
        if not returns_series.empty:
            results['volatility'] = float(returns_series.std() * np.sqrt(252) * 100)
            if returns_series.std() > 0:
                results['sharpe_ratio'] = float((returns_series.mean() * 252) / (returns_series.std() * np.sqrt(252)))
            else:
                results['sharpe_ratio'] = 0.0
            
            # Win rate
            winning_days = sum(1 for day in portfolio_history if day['Daily_PnL'] > 0)
            total_days = len(portfolio_history)
            results['win_rate'] = float((winning_days / total_days * 100) if total_days > 0 else 0)
    
    try:
        with open('data/investment_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\n[SAVED] Results saved to data/investment_results.json")
    except Exception as e:
        print(f"\n[WARNING] Could not save results: {e}")
    
    print("\n" + "=" * 60)
    print("SIMULATION COMPLETE")
    print("=" * 60)
    
    # Performance summary
    print("\n[SUMMARY] Performance Summary:")
    print(f"  Method: {method}")
    print(f"  Return: {return_pct:+.2f}%")
    
    if 'volatility' in results:
        print(f"  Risk: {results['volatility']:.2f}% volatility")
    
    if 'sharpe_ratio' in results:
        print(f"  Risk-Adjusted: {results['sharpe_ratio']:.2f} Sharpe")
    
    if quantum_success:
        print(f"  [QUANTUM] QUANTUM-ASSISTED TRADING")
        if return_pct > 0:
            print(f"  [QUANTUM] Quantum algorithm executed successfully")
        else:
            print(f"  [WARNING] Quantum executed but market conditions unfavorable")
    else:
        print(f"  [CLASSICAL] CLASSICAL TRADING ALGORITHM")
    
    print("=" * 60)
    
except FileNotFoundError as e:
    print(f"ERROR: Data file not found: {e}")
    print("Run the data pipeline first: python quantum_pipeline.py")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()