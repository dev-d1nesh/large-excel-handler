#!/usr/bin/env python3
"""Debug the last rows display issue"""

import sys
import os

# Add parent directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.data_filter import LastRowsFilter

def debug_last_rows():
    """Debug why data might not be showing"""
    
    print("🐛 DEBUG: Last Rows Display")
    print("=" * 50)
    
    try:
        # Create filter object
        filter_obj = LastRowsFilter("tests/test_sample.csv")
        print(f"✓ Filter object created")
        print(f"  Headers: {filter_obj.headers}")
        print(f"  Number of headers: {len(filter_obj.headers)}")
        print(f"  Total rows: {len(filter_obj.rows)}")
        print(f"  Sample row: {filter_obj.rows[0] if filter_obj.rows else 'No rows'}")
        
        # Test the internal methods step by step
        print("\n--- Testing _show_unfiltered_last_rows ---")
        
        num_rows = 5
        rows_to_show = filter_obj.rows[-num_rows:] if len(filter_obj.rows) > num_rows else filter_obj.rows
        print(f"Rows to show: {len(rows_to_show)}")
        print(f"Sample rows to show: {rows_to_show[:2] if rows_to_show else 'No rows'}")
        
        # Check the condition that determines display method
        print(f"\nColumn count check: {len(filter_obj.headers)} > 5? {len(filter_obj.headers) > 5}")
        
        if len(filter_obj.headers) > 5:
            print("Will use log file method (>5 columns)")
        else:
            print("Will use console display method (≤5 columns)")
        
        # Test the console display method directly
        print("\n--- Testing console display directly ---")
        filter_obj._display_in_console(rows_to_show, len(filter_obj.rows))
        
        return True
        
    except Exception as e:
        print(f"✗ Debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    debug_last_rows()