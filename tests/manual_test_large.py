#!/usr/bin/env python3
"""Manual test of large columns file"""

from data_filter import LastRowsFilter

def manual_test():
    """Manually test the large columns functionality"""
    
    print("🧪 MANUAL TEST: Large Columns File")
    print("=" * 50)
    
    try:
        # Test large columns file directly
        filter_obj = LastRowsFilter("test_large_columns.csv")
        print(f"✓ File loaded: {len(filter_obj.headers)} columns, {len(filter_obj.rows)} rows")
        
        # Call unfiltered display directly
        print("\n--- Testing unfiltered display ---")
        filter_obj._show_unfiltered_last_rows(3)
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if manual_test():
        print("\n✅ Large columns test PASSED!")
    else:
        print("\n❌ Large columns test FAILED!")