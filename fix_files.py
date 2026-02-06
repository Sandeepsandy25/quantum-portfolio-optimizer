import os

# Fix unicode characters in all Python files
def fix_unicode_in_file(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace unicode characters with Windows-safe alternatives
    replacements = {
        '✅': '[OK]',
        '❌': '[ERROR]',
        '⚠️': '[WARNING]',
        '⚛️': '[QUANTUM]',
        '📊': '[CHART]',
        '📈': '[UP]',
        '📉': '[DOWN]',
        '💰': '[MONEY]',
        '🤖': '[BOT]',
        '🔬': '[SCIENCE]',
        '🚀': '[ROCKET]',
        '💾': '[SAVE]',
        '🔍': '[SEARCH]',
        '📁': '[FOLDER]',
        '🎯': '[TARGET]',
        '⚡': '[ZAP]',
        '🔴': '[RED]',
        '🟢': '[GREEN]',
        '🟡': '[YELLOW]',
        '🧬': '[DNA]',
        '🔮': '[CRYSTAL]',
        '🎲': '[DICE]',
        '📚': '[BOOKS]',
        '🛡️': '[SHIELD]',
        '🔥': '[FIRE]',
        '💡': '[BULB]',
        '💥': '[EXPLOSION]',
        '⏰': '[CLOCK]',
        '📋': '[CLIPBOARD]'
    }
    
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Fixed {filename}")

# Fix import paths for Qiskit
def fix_qiskit_imports(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix import paths for Qiskit 1.0+
    content = content.replace(
        'from qiskit.algorithms.optimizers import COBYLA',
        'from qiskit_algorithms.optimizers import COBYLA'
    )
    content = content.replace(
        'from qiskit.algorithms import QAOA',
        'from qiskit_algorithms import QAOA'
    )
    content = content.replace(
        'from qiskit.algorithms import VQE',
        'from qiskit_algorithms import VQE'
    )
    content = content.replace(
        'from qiskit.algorithms import NumPyMinimumEigensolver',
        'from qiskit_algorithms import NumPyMinimumEigensolver'
    )
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Fixed Qiskit imports in {filename}")

# Process all Python files
python_files = [
    'download_data.py',
    'calculate_returns.py',
    'analyze_data.py',
    'qaoa_portfolio.py',
    'qaoa_portfolio_risk.py',
    'investment_bot.py',
    'quantum_pipeline.py',
    'app.py'
]

for file in python_files:
    if os.path.exists(file):
        fix_unicode_in_file(file)
        fix_qiskit_imports(file)
    else:
        print(f"File not found: {file}")

print("\n[OK] All files fixed for Windows compatibility!")