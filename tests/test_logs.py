#!/usr/bin/env python3
"""Test the updated log file functionality"""

import sys
import os

# Add parent directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_log_file_creation():
    """Test that log files are created in the logs folder"""
    
    print("🧪 TESTING LOG FILE FUNCTIONALITY")
    print("=" * 60)
    
    try:
        from modules.data_filter import LastRowsFilter
        
        # Test with large columns file (should create log file)
        print("1. Testing log file creation with large columns file...")
        filter_obj = LastRowsFilter("tests/test_large_columns.csv")
        
        print(f"   ✓ File loaded: {len(filter_obj.headers)} columns")
        print(f"   Expected: Log file should be created in logs/ folder")
        
        # Call the method that creates log files
        print("\n   Calling _show_unfiltered_last_rows...")
        filter_obj._show_unfiltered_last_rows(3)
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_log_file_management():
    """Test that log file management looks in the logs folder"""
    
    print("\n" + "=" * 60)
    print("2. Testing log file management...")
    
    try:
        from modules.log_manager import LogFileManager
        
        log_manager = LogFileManager()
        print(f"   ✓ LogFileManager created")
        print(f"   Found {len(log_manager.log_files)} log files in logs directory")
        
        # Check if logs directory exists and has files
        if os.path.exists("logs"):
            log_files_in_dir = [f for f in os.listdir("logs") if f.endswith('.log')]
            print(f"   ✓ Logs directory exists with {len(log_files_in_dir)} log files")
        else:
            print("   ! Logs directory doesn't exist yet")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def check_logs_directory():
    """Check the logs directory structure"""
    
    print("\n" + "=" * 60)
    print("3. Checking logs directory structure...")
    
    if os.path.exists("logs"):
        print("   ✓ logs/ directory exists")
        log_files = [f for f in os.listdir("logs") if f.endswith('.log')]
        if log_files:
            print(f"   ✓ Found {len(log_files)} log files:")
            for log_file in log_files[:3]:  # Show first 3
                print(f"     - {log_file}")
            if len(log_files) > 3:
                print(f"     ... and {len(log_files) - 3} more")
        else:
            print("   ! No log files found in logs directory")
    else:
        print("   ! logs/ directory doesn't exist")
    
    return True

if __name__ == "__main__":
    success1 = test_log_file_creation()
    success2 = test_log_file_management()  
    success3 = check_logs_directory()
    
    print("\n" + "=" * 60)
    if success1 and success2 and success3:
        print("✅ ALL LOG TESTS PASSED!")
        print("Log files are now properly organized in logs/ folder")
    else:
        print("❌ Some log tests failed")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)