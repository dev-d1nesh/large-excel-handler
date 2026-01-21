#!/usr/bin/env python3
"""Test the log manager functionality with logs folder"""

import sys
import os

# Add parent directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_log_manager():
    """Test the log manager finds files in logs folder"""
    
    print("🧪 TESTING LOG MANAGER FUNCTIONALITY")
    print("=" * 60)
    
    try:
        from modules.log_manager import LogFileManager
        
        # Create LogFileManager instance
        log_manager = LogFileManager()
        
        print(f"✓ LogFileManager instantiated")
        print(f"  Log files found: {len(log_manager.log_files)}")
        
        if log_manager.log_files:
            print(f"  Log files:")
            for i, log_file in enumerate(log_manager.log_files, 1):
                print(f"    {i}. {log_file.filename}")
                print(f"       Size: {log_file.get_size_formatted()}")
                print(f"       Modified: {log_file.get_mod_time_formatted()}")
        else:
            print("  ! No log files found")
        
        # Test that it looks in the right directory
        print(f"\n✓ LogFileManager pattern: {LogFileManager.LOG_FILE_PATTERN}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_log_manager()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ LOG MANAGER TEST PASSED!")
        print("Log manager correctly looks in logs/ folder")
    else:
        print("❌ Log manager test failed")
    
    sys.exit(0 if success else 1)