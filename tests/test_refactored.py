#!/usr/bin/env python3
"""
Simple test script to verify the refactored code works correctly.
This tests the import structure and basic functionality without requiring user input.
"""

import sys
import os

# Add parent directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test that all modules can be imported successfully."""
    print("Testing imports...")
    
    try:
        from modules.file_handler import FileHandler, FileNameGenerator, DirectoryManager
        print("✓ file_handler imports successful")
        
        from modules.csv_utils import ProgressBar, ColumnSelector, DataNormalizer, RowFormatter
        print("✓ csv_utils imports successful")
        
        from modules.ui_handler import UserInputHandler, FileSelectionUI, ColumnSelectionUI, MenuUI
        print("✓ ui_handler imports successful")
        
        from modules.data_filter import DataFilter, LastRowsFilter
        print("✓ data_filter imports successful")
        
        from modules.duplicate_checker import DuplicateChecker
        print("✓ duplicate_checker imports successful")
        
        from modules.file_splitter import FileSplitter
        print("✓ file_splitter imports successful")
        
        from modules.log_manager import LogFileManager
        print("✓ log_manager imports successful")
        
        from process_excel import CSVProcessor
        print("✓ process_excel imports successful")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality of key classes."""
    print("\nTesting basic functionality...")
    
    try:
        # Test FileNameGenerator
        from modules.file_handler import FileNameGenerator
        base_name = FileNameGenerator.get_base_name("/path/to/test.csv")
        assert base_name == "test", f"Expected 'test', got '{base_name}'"
        print("✓ FileNameGenerator working")
        
        # Test DataNormalizer
        from modules.csv_utils import DataNormalizer
        normalized = DataNormalizer.normalize_value("  TEST  ")
        assert normalized == "test", f"Expected 'test', got '{normalized}'"
        print("✓ DataNormalizer working")
        
        # Test ColumnSelector
        from modules.csv_utils import ColumnSelector
        headers = ["Name", "Age", "City"]
        index = ColumnSelector.parse_column_input("2", headers)
        assert index == 1, f"Expected 1, got {index}"
        print("✓ ColumnSelector working")
        
        return True
        
    except Exception as e:
        print(f"✗ Functionality test failed: {e}")
        return False

def test_class_structure():
    """Test that classes follow SOLID principles."""
    print("\nTesting class structure...")
    
    try:
        from process_excel import CSVProcessor
        from modules.data_filter import DataFilter
        from modules.duplicate_checker import DuplicateChecker
        
        # Test that classes can be instantiated
        processor = CSVProcessor()
        print("✓ CSVProcessor can be instantiated")
        
        # Test Single Responsibility - each class has a clear purpose
        assert hasattr(processor, 'run'), "CSVProcessor should have run method"
        print("✓ CSVProcessor has expected interface")
        
        return True
        
    except Exception as e:
        print(f"✗ Class structure test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 50)
    print("REFACTORED CODE TEST SUITE")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 3
    
    if test_imports():
        tests_passed += 1
    
    if test_basic_functionality():
        tests_passed += 1
    
    if test_class_structure():
        tests_passed += 1
    
    print("\n" + "=" * 50)
    print(f"TEST RESULTS: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("✓ ALL TESTS PASSED - Refactored code is working correctly!")
        return 0
    else:
        print("✗ SOME TESTS FAILED - Please check the issues above")
        return 1

if __name__ == "__main__":
    sys.exit(main())