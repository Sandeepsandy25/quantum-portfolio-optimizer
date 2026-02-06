# qaoa_portfolio_risk.py
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

print("=" * 60)
print("QUANTUM RISK-AWARE PORTFOLIO OPTIMIZATION")
print("=" * 60)

try:
    # Load data
    mean_returns = pd.read_csv("data/mean_returns.csv", index_col=0)
    cov_matrix = pd.read_csv("data/cov_matrix.csv", index_col=0)
    
    # Use 3 stocks for quantum constraints
    stocks = mean_returns.index.tolist()[:3]
    returns = mean_returns.loc[stocks, "Expected Return"].values
    cov_subset = cov_matrix.loc[stocks, stocks]
    
    print(f"Stocks: {stocks}")
    print(f"Expected returns: {returns}")
    print(f"Covariance matrix shape: {cov_subset.shape}")
    
    # Risk aversion parameter
    lambda_risk = 0.5
    
    # Import Qiskit modules
    from qiskit_optimization import QuadraticProgram
    from qiskit_optimization.algorithms import MinimumEigenOptimizer
    
    print("[OK] Basic Qiskit imports successful")
    
    # Create optimization problem
    qp = QuadraticProgram()
    for stock in stocks:
        qp.binary_var(stock)
    
    # Objective: maximize returns - lambda * risk
    linear = {}
    quadratic = {}
    
    # Linear term (returns)
    for i, stock in enumerate(stocks):
        linear[stock] = returns[i]
    
    # Quadratic term (risk / covariance)
    for i, stock_i in enumerate(stocks):
        for j, stock_j in enumerate(stocks):
            if i <= j:
                quadratic[(stock_i, stock_j)] = -lambda_risk * cov_subset.iloc[i, j]
    
    qp.maximize(linear=linear, quadratic=quadratic)
    
    # Select at most 2 stocks
    qp.linear_constraint(
        linear={stock: 1 for stock in stocks},
        sense="<=",
        rhs=2
    )
    
    print(f"Created QUBO problem with {qp.get_num_vars()} variables")
    
    # 1. Classical solution
    print("\n" + "-" * 40)
    print("1. CLASSICAL RISK-AWARE SOLUTION")
    print("-" * 40)
    
    from qiskit_algorithms import NumPyMinimumEigensolver
    
    exact_mes = NumPyMinimumEigensolver()
    exact = MinimumEigenOptimizer(exact_mes)
    classical_result = exact.solve(qp)
    
    print(f"Solution: {classical_result.x}")
    print(f"Optimal value: {classical_result.fval:.6f}")
    
    classical_selected = [stocks[i] for i, val in enumerate(classical_result.x) if val == 1]
    print(f"Selected stocks: {classical_selected}")
    
    # 2. Quantum solution with REAL quantum execution
    print("\n" + "-" * 40)
    print("2. QUANTUM RISK-AWARE SOLUTION (QAOA)")
    print("-" * 40)
    
    try:
        from qiskit_algorithms import QAOA
        from qiskit_algorithms.optimizers import COBYLA
        from qiskit_aer.primitives import Sampler as AerSampler
        
        print("Initializing quantum risk optimization...")
        sampler = AerSampler(run_options={"shots": 2048})
        
        # Create QAOA with more layers for better optimization
        qaoa = QAOA(
            sampler=sampler,
            optimizer=COBYLA(maxiter=150),
            reps=4,  # More layers for complex risk optimization
            initial_point=[0.5, 0.8, 0.3, 0.6] * 4
        )
        
        quantum_solver = MinimumEigenOptimizer(qaoa)
        print("Running quantum circuit with risk considerations...")
        
        quantum_result = quantum_solver.solve(qp)
        
        print(f"\n[SUCCESS] Quantum risk solution found!")
        print(f"Solution: {quantum_result.x}")
        print(f"Optimal value: {quantum_result.fval:.6f}")
        
        quantum_selected = [stocks[i] for i, val in enumerate(quantum_result.x) if val == 1]
        print(f"Selected stocks: {quantum_selected}")
        
        # Calculate portfolio metrics
        if quantum_selected:
            selected_indices = [stocks.index(s) for s in quantum_selected]
            port_return = sum(returns[i] for i in selected_indices)
            port_risk = np.sqrt(abs(sum(cov_subset.iloc[i, j] for i in selected_indices 
                                      for j in selected_indices))) / len(selected_indices)
            
            print(f"\nPortfolio Metrics:")
            print(f"  Expected return: {port_return:.4%}")
            print(f"  Portfolio risk: {port_risk:.6f}")
            print(f"  Risk-adjusted: {port_return/port_risk if port_risk > 0 else 0:.4f}")
            
            # Compare with classical
            if classical_selected:
                classical_indices = [stocks.index(s) for s in classical_selected]
                classical_return = sum(returns[i] for i in classical_indices)
                classical_risk = np.sqrt(abs(sum(cov_subset.iloc[i, j] for i in classical_indices 
                                              for j in classical_indices))) / len(classical_indices)
                
                print(f"\nComparison with Classical:")
                print(f"  Classical Return/Risk: {classical_return:.4%} / {classical_risk:.6f}")
                print(f"  Quantum Return/Risk:   {port_return:.4%} / {port_risk:.6f}")
                
                if port_return/port_risk > classical_return/classical_risk:
                    print("  ⚛️ Quantum found better risk-adjusted portfolio!")
        
        quantum_method = "QAOA Risk-Aware"
        selected_stocks = quantum_selected
        
        # Save quantum circuit info
        if hasattr(qaoa, 'ansatz'):
            quantum_circuit = qaoa.ansatz.decompose()
            print(f"\nQuantum Circuit Info:")
            print(f"  Qubits: {quantum_circuit.num_qubits}")
            print(f"  Depth: {quantum_circuit.depth()}")
            print(f"  Gates: {quantum_circuit.size()}")
            
            # Save the circuit
            with open('data/quantum_risk_circuit.qasm', 'w') as f:
                f.write(quantum_circuit.qasm())
            print("  Saved circuit to data/quantum_risk_circuit.qasm")
        
    except Exception as e:
        print(f"[WARNING] Quantum risk optimization failed: {str(e)}")
        print("Using classical risk solution...")
        quantum_method = "Classical Risk-Aware"
        selected_stocks = classical_selected
    
    # 3. Save results
    print("\n" + "-" * 40)
    print("3. SAVING RISK RESULTS")
    print("-" * 40)
    
    if selected_stocks:
        import json
        
        # Calculate final metrics
        selected_indices = [stocks.index(s) for s in selected_stocks]
        port_return = sum(returns[i] for i in selected_indices) if selected_indices else 0
        port_risk = np.sqrt(abs(sum(cov_subset.iloc[i, j] for i in selected_indices 
                                  for j in selected_indices))) / len(selected_indices) if selected_indices else 0
        
        results = {
            'stocks_considered': stocks,
            'selected_stocks': selected_stocks,
            'method': quantum_method,
            'quantum_executed': quantum_method.startswith("QAOA"),
            'lambda_risk': lambda_risk,
            'portfolio_return': float(port_return),
            'portfolio_risk': float(port_risk),
            'risk_adjusted_ratio': float(port_return/port_risk) if port_risk > 0 else 0,
            'classical_solution': classical_result.x.tolist(),
            'classical_value': float(classical_result.fval),
            'quantum_value': float(quantum_result.fval) if 'quantum_result' in locals() else None,
            'quantum_advantage': 'yes' if ('quantum_result' in locals() and quantum_result.fval > classical_result.fval) else 'no',
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        with open('data/quantum_risk_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"Saved risk-aware results to data/quantum_risk_results.json")
        print(f"Method: {quantum_method}")
        print(f"Selected: {selected_stocks}")
        print(f"Return: {port_return:.4%}, Risk: {port_risk:.6f}")
        print(f"Quantum Advantage: {'YES' if results['quantum_advantage'] == 'yes' else 'NO'}")
    
    print("\n" + "=" * 60)
    print("QUANTUM RISK OPTIMIZATION COMPLETE!")
    print("=" * 60)
    
except FileNotFoundError as e:
    print(f"ERROR: Data file not found: {e}")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()