#!/usr/bin/env python3
"""Test the LastRowsFilter functionality"""

from data_filter import LastRowsFilter

def test_last_rows():
    """Test the last rows functionality"""
    try:
        # Test with sample file
        filter_obj = LastRowsFilter("test_sample.csv")
        print(f"✓ LastRowsFilter created successfully")
        print(f"  Headers: {filter_obj.headers}")
        print(f"  Total rows: {len(filter_obj.rows)}")
        
        # Test unfiltered last rows display
        print("\n--- Testing unfiltered last rows ---")
        filter_obj._show_unfiltered_last_rows(5)
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing LastRowsFilter: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_last_rows()