#!/usr/bin/env python
"""
Complete Quantum Portfolio Optimization Pipeline
Run this to execute the full quantum workflow
"""

import sys
import subprocess
import time

def run_step(step_name, script_name):
    """Run a step in the pipeline"""
    print(f"\n{'='*60}")
    print(f"STEP: {step_name}")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode == 0:
            print("[OK] Success!")
            if result.stdout:
                print(result.stdout[:500])  # Print first 500 chars
        else:
            print("[ERROR] Failed!")
            print(f"Error: {result.stderr}")
            
    except subprocess.TimeoutExpired:
        print("[CLOCK] Timeout! Step took too long.")
    except Exception as e:
        print(f"[EXPLOSION] Unexpected error: {e}")
    
    elapsed = time.time() - start_time
    print(f"Time: {elapsed:.2f} seconds")
    return elapsed

def main():
    """Main pipeline execution"""
    
    print("\n" + "="*60)
    print("       QUANTUM PORTFOLIO OPTIMIZATION PIPELINE")
    print("="*60)
    
    total_time = 0
    
    # Step 1: Data collection
    total_time += run_step("1. Download Market Data", "download_data.py")
    
    # Step 2: Data processing
    total_time += run_step("2. Calculate Returns", "calculate_returns.py")
    total_time += run_step("3. Analyze Data", "analyze_data.py")
    
    # Step 3: Quantum optimization
    print(f"\n{'='*60}")
    print("QUANTUM OPTIMIZATION PHASE")
    print(f"{'='*60}")
    
    print("\n[SCIENCE] Running Quantum Portfolio Optimization...")
    quantum_time = run_step("4. Quantum Portfolio Selection", "qaoa_portfolio.py")
    total_time += quantum_time
    
    # Step 4: Risk-aware quantum optimization
    print("\n[WARNING]  Running Risk-Aware Quantum Optimization...")
    risk_time = run_step("5. Quantum Risk Optimization", "qaoa_portfolio_risk.py")
    total_time += risk_time
    
    # Step 5: Run investment simulation
    total_time += run_step("6. Investment Simulation", "investment_bot.py")
    
    print(f"\n{'='*60}")
    print("PIPELINE COMPLETE")
    print(f"{'='*60}")
    print(f"Total execution time: {total_time:.2f} seconds")
    print(f"Quantum phase time: {(quantum_time + risk_time):.2f} seconds")
    print(f"\nNext steps:")
    print("1. Run dashboard: streamlit run app.py")
    print("2. View quantum circuits: python quantum_circuit_visualizer.py")
    print("3. Check results in data/quantum_results.json")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()