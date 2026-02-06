# test_primitives.py
print("Testing Qiskit primitives...")

try:
    from qiskit.primitives import Sampler
    print("✓ Sampler available from qiskit.primitives")
except ImportError as e:
    print(f"✗ Sampler not available: {e}")

try:
    from qiskit.primitives import StatevectorSampler
    print("✓ StatevectorSampler available")
except ImportError as e:
    print(f"✗ StatevectorSampler not available: {e}")

try:
    from qiskit_aer.primitives import Sampler as AerSampler
    print("✓ AerSampler available from qiskit_aer.primitives")
except ImportError as e:
    print(f"✗ AerSampler not available: {e}")

try:
    import qiskit
    print(f"Qiskit version: {qiskit.__version__}")
    print("Checking qiskit.primitives module...")
    import qiskit.primitives as prim
    print(f"Available in primitives: {[x for x in dir(prim) if not x.startswith('_')]}")
except Exception as e:
    print(f"Error: {e}")