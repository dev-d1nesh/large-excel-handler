#!/usr/bin/env python3
"""Diagnostic tool for 'show last 10 records' functionality"""

import sys
import traceback
import os

def diagnose_issue():
    """Comprehensive diagnosis of the last rows functionality"""
    
    print("🔍 DIAGNOSTIC TOOL: Show Last 10 Records")
    print("=" * 60)
    
    issues_found = []
    
    # Test 1: Import verification
    print("1. Testing imports...")
    try:
        from data_filter import LastRowsFilter
        from ui_handler import UserInputHandler
        from file_handler import FileHandler
        print("   ✓ All imports successful")
    except ImportError as e:
        issues_found.append(f"Import error: {e}")
        print(f"   ✗ Import failed: {e}")
    
    # Test 2: Class instantiation
    print("\n2. Testing class instantiation...")
    try:
        if os.path.exists("test_sample.csv"):
            filter_obj = LastRowsFilter("test_sample.csv")
            print("   ✓ LastRowsFilter instantiated successfully")
        else:
            print("   ! test_sample.csv not found, skipping instantiation test")
    except Exception as e:
        issues_found.append(f"Instantiation error: {e}")
        print(f"   ✗ Instantiation failed: {e}")
    
    # Test 3: Method availability
    print("\n3. Testing method availability...")
    try:
        from process_excel import CSVProcessor
        processor = CSVProcessor()
        
        if hasattr(processor, '_show_last_10_rows'):
            print("   ✓ _show_last_10_rows method exists")
        else:
            issues_found.append("_show_last_10_rows method missing")
            print("   ✗ _show_last_10_rows method missing")
            
    except Exception as e:
        issues_found.append(f"Method test error: {e}")
        print(f"   ✗ Method test failed: {e}")
    
    # Test 4: CSV file format check
    print("\n4. Testing CSV handling...")
    try:
        if os.path.exists("test_sample.csv"):
            headers, rows = FileHandler.read_all_csv_data("test_sample.csv")
            print(f"   ✓ CSV read successfully: {len(headers)} columns, {len(rows)} rows")
            
            if len(rows) == 0:
                issues_found.append("CSV file has no data rows")
                print("   ✗ CSV file has no data rows")
                
        else:
            print("   ! No test CSV file available")
            
    except Exception as e:
        issues_found.append(f"CSV handling error: {e}")
        print(f"   ✗ CSV handling failed: {e}")
    
    # Test 5: Display formatting
    print("\n5. Testing display formatting...")
    try:
        from csv_utils import RowFormatter
        
        # Test basic formatting
        headers = ["Col1", "Col2"]
        rows = [["data1", "data2"]]
        widths = RowFormatter.calculate_column_widths(headers, rows)
        
        if len(widths) == len(headers):
            print("   ✓ Display formatting working")
        else:
            issues_found.append("Display formatting issue")
            print("   ✗ Display formatting issue")
            
    except Exception as e:
        issues_found.append(f"Display formatting error: {e}")
        print(f"   ✗ Display formatting failed: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    if issues_found:
        print("❌ ISSUES FOUND:")
        for i, issue in enumerate(issues_found, 1):
            print(f"   {i}. {issue}")
            
        print("\n🔧 SUGGESTED FIXES:")
        for issue in issues_found:
            if "import" in issue.lower():
                print("   - Check that all module files are in the same directory")
            elif "instantiation" in issue.lower():
                print("   - Verify CSV file exists and is readable")
            elif "method" in issue.lower():
                print("   - Check process_excel.py for correct method names")
            elif "csv" in issue.lower():
                print("   - Verify CSV file format is correct")
    else:
        print("✅ NO ISSUES FOUND - The functionality should be working correctly!")
        print("\nIf you're still experiencing problems:")
        print("1. Share the exact error message you see")
        print("2. Try running: python process_excel.py")
        print("3. Select a CSV file and choose option 4")
        
    return len(issues_found) == 0

if __name__ == "__main__":
    success = diagnose_issue()
    sys.exit(0 if success else 1)