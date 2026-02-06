import streamlit as st
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
import plotly.graph_objects as go
import numpy as np

def create_quantum_circuit(num_qubits=3, depth=2):
    """Create a QAOA-like quantum circuit"""
    qc = QuantumCircuit(num_qubits)
    
    # Initial superposition
    for qubit in range(num_qubits):
        qc.h(qubit)
    
    # QAOA layers
    for layer in range(depth):
        # Problem Hamiltonian (ZZ interactions)
        for i in range(num_qubits):
            for j in range(i+1, num_qubits):
                qc.cx(i, j)
                qc.rz(0.5 * (layer + 1), j)
                qc.cx(i, j)
        
        # Mixer Hamiltonian (X rotations)
        for qubit in range(num_qubits):
            qc.rx(1.0 * (layer + 1), qubit)
    
    qc.measure_all()
    return qc

def get_openqasm_code(qc):
    """Get OpenQASM code from QuantumCircuit"""
    try:
        # First try: Use built-in qasm method if available
        try:
            return qc.qasm()
        except AttributeError:
            pass
        
        # Second try: Use to_qasm() method if available
        try:
            if hasattr(qc, 'to_qasm'):
                return qc.to_qasm()
        except:
            pass
        
        # Third try: Manual generation
        return generate_openqasm_manual(qc)
        
    except Exception as e:
        st.error(f"Error generating OpenQASM: {e}")
        return f"# Error generating OpenQASM code: {e}"

def generate_openqasm_manual(qc):
    """Manually generate OpenQASM code"""
    # Header
    header = f"""OPENQASM 2.0;
include "qelib1.inc";
qreg q[{qc.num_qubits}];
creg c[{qc.num_qubits}];
"""
    
    operations = []
    
    # Process each instruction in the circuit
    for instruction in qc.data:
        gate = instruction.operation
        qubits = instruction.qubits
        
        # Get gate name
        gate_name = gate.name
        
        # Handle different gate types
        if gate_name == 'h':
            # Hadamard gate
            for qubit in qubits:
                # Get qubit index
                q_index = get_qubit_index(qc, qubit)
                operations.append(f"h q[{q_index}];")
                
        elif gate_name == 'cx':
            # CNOT gate
            if len(qubits) == 2:
                q0_index = get_qubit_index(qc, qubits[0])
                q1_index = get_qubit_index(qc, qubits[1])
                operations.append(f"cx q[{q0_index}],q[{q1_index}];")
                
        elif gate_name == 'rz':
            # RZ rotation gate
            if gate.params:
                param = gate.params[0]
                q_index = get_qubit_index(qc, qubits[0])
                operations.append(f"rz({param}) q[{q_index}];")
                
        elif gate_name == 'rx':
            # RX rotation gate
            if gate.params:
                param = gate.params[0]
                q_index = get_qubit_index(qc, qubits[0])
                operations.append(f"rx({param}) q[{q_index}];")
                
        elif gate_name == 'barrier':
            # Barrier
            if qubits:
                qubit_indices = [str(get_qubit_index(qc, q)) for q in qubits]
                operations.append(f"barrier q[{'],q['.join(qubit_indices)}];")
            else:
                operations.append(f"barrier q[0:{qc.num_qubits-1}];")
                
        elif gate_name == 'measure':
            # Measurement
            for i, qubit in enumerate(qubits):
                q_index = get_qubit_index(qc, qubit)
                c_index = i  # Classical bit index (assume same as qubit index)
                if i < len(instruction.clbits):
                    # Try to get actual classical bit
                    try:
                        c_index = get_clbit_index(qc, instruction.clbits[i])
                    except:
                        c_index = i
                operations.append(f"measure q[{q_index}] -> c[{c_index}];")
    
    return header + "\n".join(operations)

def get_qubit_index(qc, qubit):
    """Get the index of a qubit in the circuit"""
    # Method 1: Try to get index directly
    if hasattr(qubit, 'index'):
        return qubit.index
    
    # Method 2: Search through qubits
    for i, q in enumerate(qc.qubits):
        if q == qubit:
            return i
    
    # Method 3: Try to get from register
    try:
        if hasattr(qubit, 'register'):
            return qubit.register.index(qubit)
    except:
        pass
    
    # Method 4: Use position in qubits list
    try:
        # This should work in most cases
        return qc.qubits.index(qubit)
    except:
        # Fallback
        return 0

def get_clbit_index(qc, clbit):
    """Get the index of a classical bit in the circuit"""
    # Method 1: Try to get index directly
    if hasattr(clbit, 'index'):
        return clbit.index
    
    # Method 2: Search through classical bits
    for i, c in enumerate(qc.clbits):
        if c == clbit:
            return i
    
    return 0

def main():
    st.set_page_config(page_title="Quantum Circuit Visualizer", page_icon="⚛️", layout="wide")
    
    st.title("⚛️ Quantum Circuit Visualizer")
    st.markdown("Create quantum circuits compatible with IBM Quantum Composer")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("🔧 Circuit Parameters")
        
        # Create two columns for sliders
        col_slider1, col_slider2 = st.columns(2)
        
        with col_slider1:
            num_qubits = st.slider("Number of Qubits", 2, 10, 4, 
                                   help="Number of quantum bits in the circuit")
            depth = st.slider("Circuit Depth", 1, 5, 2, 
                              help="Number of QAOA layers")
        
        with col_slider2:
            shots = st.slider("Number of Shots", 100, 10000, 1024, 
                              help="Number of measurements for simulation")
            rotation_angle = st.slider("Rotation Angle", 0.1, 2.0, 0.5, 0.1,
                                       help="Base rotation angle for RZ and RX gates")
        
        # Advanced options
        with st.expander("⚙️ Advanced Options"):
            col_adv1, col_adv2 = st.columns(2)
            with col_adv1:
                include_barriers = st.checkbox("Include Barriers", value=False,
                                              help="Add visual barriers between layers")
            with col_adv2:
                circuit_name = st.text_input("Circuit Name", "qaoa_circuit",
                                            help="Name for the OpenQASM file")
        
        if st.button("🚀 Run Quantum Simulation", type="primary", use_container_width=True):
            # Create circuit with progress indicator
            with st.spinner("Creating quantum circuit..."):
                qc = create_quantum_circuit(num_qubits, depth)
                
                # Modify rotation angles if user changed them
                if rotation_angle != 0.5:
                    # Recreate circuit with custom rotation angles
                    qc = QuantumCircuit(num_qubits)
                    for qubit in range(num_qubits):
                        qc.h(qubit)
                    
                    for layer in range(depth):
                        for i in range(num_qubits):
                            for j in range(i+1, num_qubits):
                                qc.cx(i, j)
                                qc.rz(rotation_angle * (layer + 1), j)
                                qc.cx(i, j)
                        
                        for qubit in range(num_qubits):
                            qc.rx(1.0 * (layer + 1), qubit)
                    
                    qc.measure_all()
                
                # Add barriers if requested
                if include_barriers:
                    # Create new circuit with barriers
                    qc_with_barriers = QuantumCircuit(num_qubits)
                    for qubit in range(num_qubits):
                        qc_with_barriers.h(qubit)
                    
                    for layer in range(depth):
                        qc_with_barriers.barrier()
                        for i in range(num_qubits):
                            for j in range(i+1, num_qubits):
                                qc_with_barriers.cx(i, j)
                                qc_with_barriers.rz(rotation_angle * (layer + 1), j)
                                qc_with_barriers.cx(i, j)
                        
                        qc_with_barriers.barrier()
                        for qubit in range(num_qubits):
                            qc_with_barriers.rx(1.0 * (layer + 1), qubit)
                    
                    qc_with_barriers.barrier()
                    qc_with_barriers.measure_all()
                    qc = qc_with_barriers
            
            # Display circuit info
            st.subheader("📊 Circuit Information")
            info_col1, info_col2, info_col3, info_col4 = st.columns(4)
            with info_col1:
                st.metric("Qubits", qc.num_qubits)
            with info_col2:
                st.metric("Depth", qc.depth())
            with info_col3:
                total_gates = qc.size()  # Use size() instead of count_ops()
                st.metric("Total Gates", total_gates)
            with info_col4:
                unique_gates = len(qc.count_ops())
                st.metric("Unique Gates", unique_gates)
            
            # Show gate breakdown
            if st.checkbox("Show gate breakdown", key="gate_breakdown"):
                st.write("**Gate Counts:**")
                gate_counts = qc.count_ops()
                for gate_name, count in gate_counts.items():
                    st.write(f"- {gate_name}: {count}")
            
            # Create tabs for different views
            tab1, tab2, tab3 = st.tabs(["Circuit Diagram", "OpenQASM Code", "Simulation Results"])
            
            with tab1:
                # Draw circuit
                st.subheader("🔬 Circuit Diagram")
                try:
                    # Try to get text representation
                    circuit_text = qc.draw(output='text')
                    st.code(circuit_text, language="text")
                    
                    # Option to try matplotlib if available
                    if st.checkbox("Show graphical circuit (requires pylatexenc)", key="graphical_circuit"):
                        try:
                            fig_circuit = qc.draw('mpl', style='iqx', scale=0.8,
                                                 fold=100 if num_qubits > 5 else -1)
                            st.pyplot(fig_circuit)
                        except Exception as e:
                            st.warning(f"Graphical circuit not available: {e}")
                            st.info("Install: pip install pylatexenc matplotlib")
                except Exception as e:
                    st.warning(f"Could not generate circuit diagram: {e}")
                    # Show basic circuit info
                    gate_counts = qc.count_ops()
                    st.write("**Circuit gate counts:**")
                    for gate_name, count in gate_counts.items():
                        st.write(f"- {gate_name}: {count}")
            
            with tab2:
                st.subheader("💻 OpenQASM 2.0 Code")
                
                # Generate OpenQASM code
                openqasm_code = get_openqasm_code(qc)
                
                # Display code with syntax highlighting
                st.code(openqasm_code, language="qasm")
                
                # Download button for OpenQASM file
                st.download_button(
                    label="📥 Download OpenQASM File",
                    data=openqasm_code,
                    file_name=f"{circuit_name}.qasm",
                    mime="text/plain",
                    help="Download the circuit as OpenQASM 2.0 file for IBM Quantum Composer"
                )
                
                # Test the OpenQASM code
                if st.button("🧪 Test OpenQASM Syntax", key="test_openqasm"):
                    try:
                        # Try to create circuit from OpenQASM
                        test_circuit = QuantumCircuit.from_qasm_str(openqasm_code)
                        st.success("✅ OpenQASM syntax is valid!")
                        st.info(f"Test circuit created with {test_circuit.num_qubits} qubits")
                    except Exception as e:
                        st.error(f"❌ OpenQASM syntax error: {e}")
                
                # IBM Quantum Composer instructions
                st.info("""
                **IBM Quantum Composer Instructions:**
                1. Go to [IBM Quantum Composer](https://quantum-computing.ibm.com/composer)
                2. Click on "New Circuit"
                3. Click on the menu (⋮) and select "Import"
                4. Upload the downloaded .qasm file
                5. The circuit will load automatically
                """)
            
            with tab3:
                # Run simulation
                st.subheader("📈 Simulation Results")
                with st.spinner(f"Running quantum simulation ({shots} shots)..."):
                    backend = AerSimulator()
                    job = backend.run(qc, shots=shots)
                    result = job.result()
                    counts = result.get_counts()
                
                # Create histogram
                fig = go.Figure(data=[
                    go.Bar(
                        x=list(counts.keys()),
                        y=list(counts.values()),
                        marker_color='#00d4aa',
                        hovertemplate="State: %{x}<br>Count: %{y}<br>Probability: %{customdata:.2%}<extra></extra>",
                        customdata=[c/shots for c in counts.values()]
                    )
                ])
                
                fig.update_layout(
                    title=f"Measurement Results ({shots} shots)",
                    xaxis_title="Quantum State",
                    yaxis_title="Count",
                    template="plotly_dark",
                    height=500,
                    hovermode="x unified"
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Show probabilities in a table
                st.subheader("📊 State Probabilities")
                
                # Create dataframe for results
                results_data = []
                for state, count in sorted(counts.items(), key=lambda x: x[1], reverse=True):
                    prob = count / shots
                    portfolio_str = ""
                    for bit in state:
                        portfolio_str += "✓" if bit == '1' else "✗"
                    results_data.append({
                        "State": state,
                        "Count": count,
                        "Probability": f"{prob:.2%}",
                        "Portfolio": portfolio_str
                    })
                
                # Display as table
                st.dataframe(results_data, use_container_width=True, hide_index=True)
                
                # Portfolio interpretation
                st.subheader("🏦 Portfolio Interpretation")
                st.markdown("""
                **Mapping:**
                - Each qubit = 1 stock
                - ✓ (|1⟩) = Include in portfolio
                - ✗ (|0⟩) = Exclude from portfolio
                """)
                
                # Show top portfolio combinations
                st.markdown("**Top Portfolio Combinations:**")
                top_states = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:3]
                
                for i, (state, count) in enumerate(top_states):
                    prob = count / shots
                    with st.container():
                        col_state, col_prob = st.columns([1, 3])
                        with col_state:
                            st.markdown(f"**{i+1}. State {state}**")
                        with col_prob:
                            st.progress(prob, text=f"{prob:.2%} probability")
                    
                    # Show qubit selection
                    st.markdown("**Qubit Selection:**")
                    cols = st.columns(num_qubits)
                    for j, (bit, col) in enumerate(zip(state, cols)):
                        with col:
                            if bit == '1':
                                st.success(f"Q{j}: ✓")
                            else:
                                st.info(f"Q{j}: ✗")
                    
                    st.divider()
    
    with col2:
        st.header("ℹ️ Quantum Computing Info")
        
        # Quick stats
        st.metric("Maximum Qubits", "10", "IBM Quantum Composer Limit")
        st.metric("QAOA Layers", "5", "Optimization Depth")
        
        # Information sections
        with st.expander("🔬 Qubit States", expanded=True):
            st.markdown("""
            **Basic States:**
            - |0⟩ = Ground state
            - |1⟩ = Excited state
            
            **Superposition:**
            - α|0⟩ + β|1⟩
            - |α|² + |β|² = 1
            """)
        
        with st.expander("📁 OpenQASM Methods", expanded=True):
            st.markdown("""
            **Qiskit Version Issues:**
            - Older: `qc.qasm()`
            - Newer: `QuantumCircuit.from_qasm_str()`
            
            **This app tries:**
            1. Direct `qasm()` method
            2. String representation
            3. Manual OpenQASM generation
            """)
        
        with st.expander("⚛️ QAOA Algorithm"):
            st.markdown("""
            **Quantum Approximate Optimization Algorithm:**
            1. **Hadamard (H)**: Initialize superposition
            2. **Problem Unitary**: Encode cost function
            3. **Mixer Unitary**: Explore solution space
            4. **Measurement**: Read quantum state
            
            **Used for:** Portfolio optimization, Max-Cut, etc.
            """)
        
        with st.expander("🔗 Useful Links"):
            st.markdown("""
            - [IBM Quantum Composer](https://quantum-computing.ibm.com/composer)
            - [OpenQASM Documentation](https://github.com/Qiskit/openqasm)
            - [Qiskit Tutorials](https://qiskit.org/documentation/tutorials.html)
            - [QAOA Algorithm](https://qiskit.org/textbook/ch-applications/qaoa.html)
            """)
        
        # Qiskit version info
        try:
            import qiskit
            st.info(f"**Qiskit Version:** {qiskit.__version__}")
        except:
            pass
        
        # Warning/Info box
        st.warning("""
        **Note:** This is a classical simulation of quantum circuits. 
        Real quantum advantage requires access to quantum hardware.
        """)

if __name__ == "__main__":
    main()