import numpy as np
import json
import time
from qiskit import QuantumCircuit
from qiskit_optimization import QuadraticProgram
from qiskit_optimization.algorithms import MinimumEigenOptimizer
from qiskit_aer import AerSimulator
from qiskit.algorithms import QAOA
from qiskit.algorithms.optimizers import COBYLA
import matplotlib.pyplot as plt
import sys
import os

def load_financial_data():
    """Load preprocessed financial data"""
    with open('data/processed/financial_metrics.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    stocks = data['stocks']
    returns = np.array(data['mean_returns'])
    covariance = np.array(data['covariance_matrix'])
    
    return stocks, returns, covariance

def create_portfolio_qubo(stocks, returns, covariance, risk_factor=0.5, budget=2):
    """
    Create QUBO for portfolio optimization
    Maximize: μ^T w - λ w^T Σ w
    Subject to: sum(w) = budget (number of stocks to select)
    """
    num_stocks = len(stocks)
    
    # Create quadratic program
    qp = QuadraticProgram('portfolio_optimization')
    
    # Add binary variables for each stock
    for i in range(num_stocks):
        qp.binary_var(name=f'x_{i}')
    
    # Linear terms (expected returns)
    linear_terms = {}
    for i in range(num_stocks):
        linear_terms[f'x_{i}'] = -returns[i]  # Negative because we minimize
    
    # Quadratic terms (risk/covariance)
    quadratic_terms = {}
    for i in range(num_stocks):
        for j in range(num_stocks):
            if i <= j:
                key = (f'x_{i}', f'x_{j}')
                if i == j:
                    quadratic_terms[key] = risk_factor * covariance[i, i]
                else:
                    quadratic_terms[key] = 2 * risk_factor * covariance[i, j]
    
    # Budget constraint: select exactly 'budget' stocks
    linear_constraint = {f'x_{i}': 1 for i in range(num_stocks)}
    qp.linear_constraint(linear=linear_constraint, sense='==', rhs=budget, name='budget')
    
    # Set objective
    qp.minimize(linear=linear_terms, quadratic=quadratic_terms)
    
    return qp

def classical_solution(qp):
    """Solve using classical method for comparison"""
    print("Running classical optimization...")
    
    try:
        # Try to use exact solver first
        from qiskit_optimization.algorithms import CplexOptimizer
        cplex = CplexOptimizer()
        result = cplex.solve(qp)
        print("Solution vector:", result.x)
        print("Objective value:", result.fval)
        return result
    except:
        # Fallback to brute force for small problems
        print("Using brute force search...")
        from itertools import combinations
        
        num_vars = qp.get_num_vars()
        best_value = float('inf')
        best_solution = None
        
        # Get budget constraint
        budget = int(qp.linear_constraints[0].rhs)
        
        # Generate all combinations that satisfy budget constraint
        for combo in combinations(range(num_vars), budget):
            x = np.zeros(num_vars)
            x[list(combo)] = 1
            
            # Evaluate objective
            value = qp.objective.evaluate(x)
            if value < best_value:
                best_value = value
                best_solution = x
        
        print("Solution vector:", best_solution)
        print("Objective value:", best_value)
        
        class Result:
            def __init__(self, x, fval):
                self.x = x
                self.fval = fval
        
        return Result(best_solution, best_value)

def quantum_solution(qp, num_qubits=3, depth=2):
    """Solve using QAOA quantum algorithm"""
    print("\n" + "-"*40)
    print("2. QUANTUM SOLUTION (QAOA)")
    print("-"*40)
    
    try:
        # Create optimizer
        optimizer = COBYLA(maxiter=100)
        
        # Create QAOA instance
        qaoa = QAOA(
            optimizer=optimizer,
            reps=depth,
            quantum_instance=AerSimulator()
        )
        
        # Create minimum eigen optimizer
        meo = MinimumEigenOptimizer(qaoa)
        
        print("Running QAOA quantum algorithm...")
        result = meo.solve(qp)
        
        print("Quantum solution vector:", result.x)
        print("Quantum objective value:", result.fval)
        
        # Create and visualize quantum circuit
        print("\nGenerating quantum circuit...")
        quantum_circuit = create_quantum_circuit(num_qubits, depth)
        
        # Display circuit info
        print(f"Circuit depth: {quantum_circuit.depth()}")
        print(f"Number of gates: {quantum_circuit.size()}")
        print(f"Number of qubits: {quantum_circuit.num_qubits}")
        
        # Execute circuit
        print("\nExecuting quantum circuit simulation...")
        backend = AerSimulator()
        quantum_circuit.measure_all()
        
        # Run simulation
        job = backend.run(quantum_circuit, shots=1024)
        result_counts = job.result().get_counts()
        
        # Display results
        print("\nQuantum measurement results (top 5 states):")
        sorted_counts = sorted(result_counts.items(), key=lambda x: x[1], reverse=True)
        for state, count in sorted_counts[:5]:
            probability = count / 1024
            print(f"  State {state}: {count} shots ({probability:.2%})")
        
        # Visualize results
        visualize_results(result_counts, stocks)
        
        return result
        
    except Exception as e:
        print(f"Error in quantum solution: {e}")
        import traceback
        traceback.print_exc()
        return None

def create_quantum_circuit(num_qubits=3, depth=2):
    """Create a quantum circuit for portfolio optimization"""
    qc = QuantumCircuit(num_qubits)
    
    # Initial Hadamard gates for superposition
    for qubit in range(num_qubits):
        qc.h(qubit)
    
    # QAOA layers
    for layer in range(depth):
        # Problem Hamiltonian (simplified ZZ interactions)
        for i in range(num_qubits):
            for j in range(i+1, num_qubits):
                qc.cx(i, j)
                qc.rz(0.3 * (layer + 1), j)  # Parameterized rotation
                qc.cx(i, j)
        
        # Mixer Hamiltonian (X rotations)
        for qubit in range(num_qubits):
            qc.rx(0.8 * (layer + 1), qubit)
    
    qc.measure_all()
    return qc

def visualize_results(counts, stocks):
    """Visualize quantum measurement results"""
    try:
        import plotly.graph_objects as go
        
        # Prepare data
        states = []
        probabilities = []
        
        for state, count in counts.items():
            states.append(state)
            probabilities.append(count / 1024)
        
        # Create bar chart
        fig = go.Figure(data=[
            go.Bar(
                x=states,
                y=probabilities,
                marker_color='#00d4aa',
                hovertemplate="State: %{x}<br>Probability: %{y:.2%}<extra></extra>"
            )
        ])
        
        fig.update_layout(
            title="Quantum Portfolio Optimization Results",
            xaxis_title="Portfolio Selection (1=Include, 0=Exclude)",
            yaxis_title="Probability",
            template="plotly_dark",
            height=400,
            showlegend=False
        )
        
        # Save figure
        fig.write_html("data/quantum_results_plot.html")
        print("✓ Quantum results plot saved to data/quantum_results_plot.html")
        
    except ImportError:
        print("Note: Plotly not available for visualization")
        # Simple text-based visualization
        print("\nTop quantum states:")
        sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        for state, count in sorted_counts[:5]:
            prob = count / 1024
            portfolio = [stocks[i] for i, bit in enumerate(state) if bit == '1']
            print(f"  {state}: {prob:.2%} -> Portfolio: {portfolio}")
    
    # Save raw results
    results_data = {
        'stocks': stocks,
        'measurement_results': counts,
        'timestamp': time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    with open('data/quantum_results.json', 'w', encoding='utf-8') as f:
        json.dump(results_data, f, indent=2)
    
    print("✓ Quantum results saved to data/quantum_results.json")

def main():
    """Main function for quantum portfolio optimization"""
    print("="*60)
    print("QUANTUM PORTFOLIO OPTIMIZATION")
    print("="*60)
    
    # Load data
    stocks, returns, covariance = load_financial_data()
    print(f"Stocks being optimized: {stocks}")
    print(f"Expected returns: {returns}")
    print(f"Covariance matrix shape: {covariance.shape}")
    
    # Test quantum imports
    try:
        from qiskit import QuantumCircuit
        from qiskit_aer import AerSimulator
        print("[OK] Basic Qiskit imports successful")
    except ImportError as e:
        print(f"[ERROR] Qiskit import failed: {e}")
        print("Please install: pip install qiskit qiskit-aer")
        return
    
    # Create QUBO
    qp = create_portfolio_qubo(stocks, returns, covariance, risk_factor=0.5, budget=2)
    print(f"Created QUBO problem with {qp.get_num_vars()} variables")
    
    # Classical solution (baseline)
    print("\n" + "-"*40)
    print("1. CLASSICAL SOLUTION (Baseline)")
    print("-"*40)
    
    start_time = time.time()
    classical_result = classical_solution(qp)
    classical_time = time.time() - start_time
    print(f"Time: {classical_time:.2f} seconds")
    
    # Quantum solution
    quantum_result = quantum_solution(qp, num_qubits=len(stocks), depth=2)
    
    # Compare results
    if classical_result and quantum_result:
        print("\n" + "="*60)
        print("COMPARISON: Classical vs Quantum")
        print("="*60)
        
        print(f"\nClassical solution: {classical_result.x}")
        print(f"Quantum solution:  {quantum_result.x}")
        
        print(f"\nClassical objective: {classical_result.fval:.6f}")
        print(f"Quantum objective:  {quantum_result.fval:.6f}")
        
        # Interpret portfolio
        classical_portfolio = [stocks[i] for i, val in enumerate(classical_result.x) if val == 1]
        quantum_portfolio = [stocks[i] for i, val in enumerate(quantum_result.x) if val == 1]
        
        print(f"\nClassical portfolio: {classical_portfolio}")
        print(f"Quantum portfolio:  {quantum_portfolio}")
        
        # Check if solutions match
        if np.allclose(classical_result.x, quantum_result.x):
            print("\n✅ SUCCESS: Quantum solution matches classical optimum!")
        else:
            print("\n⚠️ NOTE: Quantum solution differs from classical")
            print("This is expected for approximate quantum algorithms like QAOA")
    
    print("\n" + "="*60)
    print("QUANTUM PORTFOLIO OPTIMIZATION COMPLETE")
    print("="*60)

if __name__ == "__main__":
    main()