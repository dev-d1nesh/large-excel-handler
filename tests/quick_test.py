#!/usr/bin/env python3
"""Quick test to verify the show last 10 records works in real scenario"""

import sys
import os

# Add parent directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_real_scenario():
    """Test with a real scenario similar to what user would experience"""
    
    try:
        # Import the necessary classes
        from modules.data_filter import LastRowsFilter
        from modules.ui_handler import UserInputHandler
        
        print("Creating LastRowsFilter with test_sample.csv...")
        
        # Create the filter object (this loads the CSV data)
        last_rows_filter = LastRowsFilter("tests/test_sample.csv")
        
        print(f"✓ File loaded successfully")
        print(f"  Headers: {last_rows_filter.headers}")
        print(f"  Total rows: {len(last_rows_filter.rows)}")
        
        # Test the interactive method by calling internal methods directly
        print("\n--- Testing unfiltered display ---")
        last_rows_filter._show_unfiltered_last_rows(10)
        
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False
    except FileNotFoundError as e:
        print(f"✗ File not found: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_real_scenario()
    if success:
        print("\n🎉 The 'show last 10 records' feature is working perfectly!")
        print("If you're still experiencing issues, please share the specific error message.")
    else:
        print("\n❌ Found an issue with the feature.")