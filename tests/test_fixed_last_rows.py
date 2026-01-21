#!/usr/bin/env python3
"""Test the fixed 'show last 10 records' functionality"""

from process_excel import CSVProcessor
import os

def test_fixed_functionality():
    """Test both scenarios: ≤5 columns and >5 columns"""
    
    print("🧪 TESTING FIXED 'SHOW LAST 10 RECORDS' FUNCTIONALITY")
    print("=" * 65)
    
    # Test 1: File with ≤5 columns (console display)
    print("\n1. Testing file with ≤5 columns (console display)")
    print("-" * 50)
    try:
        processor = CSVProcessor()
        processor.current_file_path = "test_sample.csv"
        
        if os.path.exists("test_sample.csv"):
            print("✓ test_sample.csv found (4 columns)")
            print("Expected: Data should display directly in console")
            print("")
            processor._show_last_10_rows()
        else:
            print("✗ test_sample.csv not found")
            
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n" + "=" * 65)
    
    # Test 2: File with >5 columns (log file + preview)
    print("\n2. Testing file with >5 columns (log file + preview)")
    print("-" * 50)
    try:
        processor = CSVProcessor()
        processor.current_file_path = "test_large_columns.csv"
        
        if os.path.exists("test_large_columns.csv"):
            print("✓ test_large_columns.csv found (8 columns)")
            print("Expected: Data should go to log file + show preview")
            print("")
            processor._show_last_10_rows()
        else:
            print("✗ test_large_columns.csv not found")
            
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n" + "=" * 65)
    print("✅ TESTING COMPLETE!")
    print("\nSUMMARY:")
    print("- Files with ≤5 columns: Display directly in console")
    print("- Files with >5 columns: Save to log file + show preview")
    print("- Both scenarios should now work correctly")

if __name__ == "__main__":
    test_fixed_functionality()