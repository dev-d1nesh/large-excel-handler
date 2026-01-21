#!/usr/bin/env python3
"""Debug with file that has >5 columns"""

from data_filter import LastRowsFilter

def debug_large_columns():
    """Debug with a file that has more than 5 columns"""
    
    print("🐛 DEBUG: Large Columns File")
    print("=" * 50)
    
    try:
        # Create filter object
        filter_obj = LastRowsFilter("test_large_columns.csv")
        print(f"✓ Filter object created")
        print(f"  Headers: {filter_obj.headers}")
        print(f"  Number of headers: {len(filter_obj.headers)}")
        print(f"  Total rows: {len(filter_obj.rows)}")
        
        # Check the condition that determines display method
        print(f"\nColumn count check: {len(filter_obj.headers)} > 5? {len(filter_obj.headers) > 5}")
        
        if len(filter_obj.headers) > 5:
            print("Will use log file method (>5 columns)")
            print("This means data gets saved to a .log file instead of displayed on screen!")
        else:
            print("Will use console display method (≤5 columns)")
        
        # Call the actual method to see what happens
        print("\n--- Calling _show_unfiltered_last_rows ---")
        filter_obj._show_unfiltered_last_rows(3)
        
        return True
        
    except Exception as e:
        print(f"✗ Debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    debug_large_columns()