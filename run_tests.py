#!/usr/bin/env python3
"""
Test Runner for CSV Handler

This script runs various test suites to verify the CSV Handler application
works correctly after refactoring and reorganization.
"""

import sys
import os
import subprocess
from pathlib import Path

def run_test_file(test_file: str) -> bool:
    """Run a specific test file and return success status"""
    try:
        print(f"\n{'='*60}")
        print(f"Running: {test_file}")
        print(f"{'='*60}")
        
        result = subprocess.run([sys.executable, test_file], 
                              capture_output=False, 
                              cwd='tests')
        
        if result.returncode == 0:
            print(f"✅ {test_file} PASSED")
            return True
        else:
            print(f"❌ {test_file} FAILED")
            return False
            
    except Exception as e:
        print(f"❌ Error running {test_file}: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 CSV HANDLER TEST SUITE")
    print("=" * 60)
    
    # Define test files to run
    test_files = [
        'test_refactored.py',
        'test_reorganized.py',
        'test_integration.py',
        'quick_test.py',
    ]
    
    # Check if tests directory exists
    if not os.path.exists('tests'):
        print("❌ Tests directory not found!")
        return False
    
    # Run each test
    passed = 0
    total = len(test_files)
    
    for test_file in test_files:
        test_path = Path('tests') / test_file
        if test_path.exists():
            if run_test_file(test_file):
                passed += 1
        else:
            print(f"⚠️  Test file not found: {test_file}")
    
    # Summary
    print(f"\n{'='*60}")
    print(f"TEST SUMMARY: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED!")
        return True
    else:
        print("❌ Some tests failed")
        return False

def run_debug_tests():
    """Run debug/diagnostic tests"""
    print("\n🔍 RUNNING DEBUG TESTS")
    print("=" * 60)
    
    debug_files = [
        'debug_last_rows.py',
        'debug_large_columns.py',
    ]
    
    for debug_file in debug_files:
        debug_path = Path('tests') / debug_file
        if debug_path.exists():
            print(f"\n--- Running {debug_file} ---")
            try:
                subprocess.run([sys.executable, debug_file], cwd='tests')
            except Exception as e:
                print(f"Error running {debug_file}: {e}")

if __name__ == "__main__":
    success = main()
    
    # Optionally run debug tests
    user_input = input("\nRun debug tests too? (y/n): ").strip().lower()
    if user_input in ['y', 'yes']:
        run_debug_tests()
    
    sys.exit(0 if success else 1)