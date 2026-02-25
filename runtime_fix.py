import sys
import os

# Get actual project root directory
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# Force Python to treat this directory as importable
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

print("Project root added to PYTHONPATH:", PROJECT_ROOT)