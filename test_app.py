import sys
print(f"Python version: {sys.version}")
print(f"Python path: {sys.path}")

try:
    import streamlit
    print(f"Streamlit version: {streamlit.__version__}")
except ImportError as e:
    print(f"Streamlit import error: {e}")