#!/usr/bin/env python3
"""Test the main menu functionality for show last 10 rows"""

from process_excel import CSVProcessor

def test_show_last_rows():
    """Test the show last 10 rows functionality from main processor"""
    try:
        processor = CSVProcessor()
        processor.current_file_path = "test_sample.csv"
        
        print("Testing _show_last_10_rows method...")
        processor._show_last_10_rows()
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing show_last_10_rows: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_show_last_rows()