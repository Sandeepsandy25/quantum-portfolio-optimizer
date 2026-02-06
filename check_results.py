import json
import pandas as pd
from datetime import datetime

def view_quantum_results():
    """View and analyze quantum results"""
    print("=" * 60)
    print("QUANTUM RESULTS ANALYSIS")
    print("=" * 60)
    
    try:
        # Load the results
        with open('data/quantum_results.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"📅 Results timestamp: {data.get('timestamp', 'Unknown')}")
        print(f"⚛️ Method used: {data.get('method', 'Unknown')}")
        
        # Display stocks being analyzed
        if 'stocks' in data:
            print(f"\n📊 Stocks analyzed:")
            for i, stock in enumerate(data['stocks']):
                print(f"  Qubit {i}: {stock}")
        
        # Display measurement results
        if 'measurement_results' in data:
            results = data['measurement_results']
            total_shots = sum(results.values())
            
            print(f"\n📈 Quantum Measurement Results:")
            print(f"  Total shots: {total_shots}")
            print(f"  Unique states: {len(results)}")
            
            # Sort by probability
            sorted_results = sorted(results.items(), key=lambda x: x[1], reverse=True)
            
            print(f"\n🔝 Top 5 quantum states:")
            for i, (state, count) in enumerate(sorted_results[:5]):
                probability = count / total_shots
                print(f"  {i+1}. State {state}: {count} shots ({probability:.2%})")
                
                # Interpret as portfolio
                if 'stocks' in data:
                    portfolio = []
                    for j, bit in enumerate(state):
                        if bit == '1' and j < len(data['stocks']):
                            portfolio.append(data['stocks'][j])
                    print(f"     Portfolio: {portfolio}")
        
        # Display classical comparison if available
        if 'classical_solution' in data and 'quantum_solution' in data:
            print(f"\n⚖️ Classical vs Quantum Comparison:")
            print(f"  Classical solution: {data['classical_solution']}")
            print(f"  Quantum solution: {data['quantum_solution']}")
            
            if data['classical_solution'] == data['quantum_solution']:
                print("  ✅ Quantum matched classical optimum!")
            else:
                print("  ⚠️ Quantum found different solution")
        
        # Display quantum advantage if available
        if 'quantum_advantage' in data:
            print(f"\n🎯 Quantum Advantage:")
            print(f"  Advantage detected: {'✅ YES' if data['quantum_advantage'] else '❌ NO'}")
        
        # Display any additional metrics
        if 'metrics' in data:
            print(f"\n📊 Performance Metrics:")
            for key, value in data['metrics'].items():
                print(f"  {key}: {value}")
        
        # Check for errors or warnings
        if 'error' in data:
            print(f"\n⚠️ Errors encountered:")
            print(f"  {data['error']}")
        
        if 'warnings' in data:
            print(f"\n⚠️ Warnings:")
            for warning in data['warnings']:
                print(f"  - {warning}")
        
        print("\n" + "=" * 60)
        print("ANALYSIS COMPLETE")
        print("=" * 60)
        
        # Offer to save as CSV
        save_csv = input("\n💾 Save results as CSV? (y/n): ").lower()
        if save_csv == 'y':
            save_results_as_csv(data)
            
    except FileNotFoundError:
        print("❌ File not found: data/quantum_results.json")
        print("Run the quantum pipeline first: python quantum_pipeline.py")
    except json.JSONDecodeError:
        print("❌ Error reading JSON file. File might be corrupted.")
    except Exception as e:
        print(f"❌ Error: {e}")

def save_results_as_csv(data):
    """Save quantum results as CSV for easy viewing"""
    try:
        # Create a dataframe for measurement results
        if 'measurement_results' in data:
            results = data['measurement_results']
            total_shots = sum(results.values())
            
            rows = []
            for state, count in results.items():
                probability = count / total_shots
                
                # Interpret portfolio
                portfolio = []
                if 'stocks' in data:
                    for i, bit in enumerate(state):
                        if bit == '1' and i < len(data['stocks']):
                            portfolio.append(data['stocks'][i])
                
                rows.append({
                    'quantum_state': state,
                    'count': count,
                    'probability': probability,
                    'portfolio': ', '.join(portfolio) if portfolio else 'Empty'
                })
            
            df = pd.DataFrame(rows)
            df = df.sort_values('count', ascending=False)
            
            # Save to CSV
            csv_filename = 'data/quantum_results_analysis.csv'
            df.to_csv(csv_filename, index=False)
            print(f"✅ Results saved to {csv_filename}")
            print(f"📊 Top 5 rows saved:")
            print(df.head().to_string())
            
    except Exception as e:
        print(f"❌ Error saving CSV: {e}")

def view_investment_results():
    """Also check investment results if available"""
    try:
        with open('data/investment_results.json', 'r', encoding='utf-8') as f:
            inv_data = json.load(f)
        
        print("\n" + "=" * 60)
        print("INVESTMENT SIMULATION RESULTS")
        print("=" * 60)
        
        print(f"Method: {inv_data.get('method', 'Unknown')}")
        print(f"Initial Capital: ₹{inv_data.get('initial_capital', 0):,.2f}")
        print(f"Final Value: ₹{inv_data.get('final_value', 0):,.2f}")
        print(f"Profit/Loss: ₹{inv_data.get('profit_loss', 0):+,.2f}")
        print(f"Return: {inv_data.get('return_percentage', 0):+.2f}%")
        print(f"Quantum Success: {'Yes' if inv_data.get('quantum_success') else 'No'}")
        
        if 'volatility' in inv_data:
            print(f"Volatility: {inv_data['volatility']:.2f}%")
        if 'sharpe_ratio' in inv_data:
            print(f"Sharpe Ratio: {inv_data['sharpe_ratio']:.2f}")
        
    except FileNotFoundError:
        print("\nℹ️ No investment results found (data/investment_results.json)")
    except Exception as e:
        print(f"\n⚠️ Could not load investment results: {e}")

if __name__ == "__main__":
    view_quantum_results()
    view_investment_results()
    
    # Offer to show raw JSON
    show_raw = input("\n📄 Show raw JSON content? (y/n): ").lower()
    if show_raw == 'y':
        try:
            with open('data/quantum_results.json', 'r', encoding='utf-8') as f:
                content = json.load(f)
            print("\n" + "=" * 60)
            print("RAW JSON CONTENT")
            print("=" * 60)
            print(json.dumps(content, indent=2))
        except:
            print("Could not display raw JSON")