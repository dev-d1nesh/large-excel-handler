"""
CSV Handler Tests Package

This package contains all test files for the CSV Handler application.

Test Categories:
- Unit tests: Individual module testing
- Integration tests: Cross-module functionality testing
- Debug tests: Debugging and troubleshooting utilities
- Manual tests: Manual testing scripts

Test Files:
- test_refactored.py: Basic refactored structure tests
- test_reorganized.py: Folder organization tests
- test_integration.py: End-to-end integration tests
- debug_*.py: Debug utilities for specific issues
- manual_test_*.py: Manual testing scripts
- quick_test.py: Quick functionality verification
"""

import sys
import os

# Add parent directory to path for imports
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

__version__ = "1.0.0"
__author__ = "CSV Handler Test Team"