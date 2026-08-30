"""
Top-level conftest.py for the backend test suite.
Ensures the Python path includes the backend root so `app` is importable.
"""
import sys
import os

# Make sure the project root is in sys.path
sys.path.insert(0, os.path.dirname(__file__))
