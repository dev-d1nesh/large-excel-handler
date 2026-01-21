import os
from typing import List, Tuple
from datetime import datetime
from .file_handler import DirectoryManager
from .ui_handler import UserInputHandler, MenuUI


class LogFileInfo:
    def __init__(self, filename: str):
        self.filename = filename
        self.full_path = os.path.abspath(filename)
        self.size = os.path.getsize(filename)
        self.modification_time = DirectoryManager.get_file_modification_time(filename)
        self.formatted_mod_time = datetime.fromtimestamp(self.modification_time)
    
    def get_size_formatted(self) -> str:
        return f"{self.size} bytes"
    
    def get_mod_time_formatted(self) -> str:
        return self.formatted_mod_time.strftime('%Y-%m-%d %H:%M:%S')


class LogFileManager:
    LOG_FILE_PATTERN = "logs/last_10_rows_*.log"
    
    def __init__(self):
        self.log_files = self._discover_log_files()
    
    def manage_logs_interactive(self) -> None:
        if not self._has_log_files():
            print("No log files found in logs directory.")
            return
        
        self._display_log_files()
        
        while True:
            choice = MenuUI.show_log_management_menu()
            
            if choice == '1':
                self._delete_specific_file()
            elif choice == '2':
                self._delete_all_files()
            elif choice == '3':
                self._delete_old_files()
            elif choice == '4':
                self._view_file_content()
            elif choice == '5':
                break
            else:
                print("Invalid choice. Please enter 1, 2, 3, 4, or 5.")
            
            self._refresh_log_files_if_needed(choice)
            
            if not self._has_log_files():
                print("\nNo log files remaining.")
                break
    
    def _discover_log_files(self) -> List[LogFileInfo]:
        log_file_paths = DirectoryManager.find_files_by_pattern(self.LOG_FILE_PATTERN)
        log_files = [LogFileInfo(path) for path in log_file_paths]
        return sorted(log_files, key=lambda x: x.modification_time, reverse=True)
    
    def _has_log_files(self) -> bool:
        return len(self.log_files) > 0
    
    def _display_log_files(self) -> None:
        print(f"\nFound {len(self.log_files)} log file(s):")
        print("="*80)
        
        for i, log_file in enumerate(self.log_files, 1):
            print(f"{i}. {log_file.filename}")
            print(f"   Size: {log_file.get_size_formatted()} | Modified: {log_file.get_mod_time_formatted()}")
        
        print("="*80)
    
    def _delete_specific_file(self) -> None:
        try:
            file_num = UserInputHandler.get_number_input(
                f"Enter file number to delete (1-{len(self.log_files)}): ",
                min_val=1, max_val=len(self.log_files)
            )
            
            if file_num is None:
                return
            
            log_file = self.log_files[file_num - 1]
            
            if UserInputHandler.get_yes_no_input(f"Delete '{log_file.filename}'?"):
                self._delete_file_safely(log_file)
                self.log_files.remove(log_file)
            else:
                print("Deletion cancelled.")
                
        except (ValueError, IndexError):
            print("Invalid file number.")
    
    def _delete_all_files(self) -> None:
        if UserInputHandler.get_yes_no_input(f"Delete ALL {len(self.log_files)} log files?"):
            deleted_count = 0
            files_to_delete = self.log_files.copy()
            
            for log_file in files_to_delete:
                if self._delete_file_safely(log_file):
                    deleted_count += 1
                    self.log_files.remove(log_file)
            
            print(f"Deleted {deleted_count} out of {len(files_to_delete)} log files.")
        else:
            print("Deletion cancelled.")
    
    def _delete_old_files(self) -> None:
        if len(self.log_files) <= 5:
            print("5 or fewer log files exist. No files to delete.")
            return
        
        files_to_delete = self.log_files[5:]
        
        if UserInputHandler.get_yes_no_input(f"Delete {len(files_to_delete)} old log files (keeping latest 5)?"):
            deleted_count = 0
            
            for log_file in files_to_delete:
                if self._delete_file_safely(log_file):
                    deleted_count += 1
                    self.log_files.remove(log_file)
            
            print(f"Deleted {deleted_count} old log files. Kept latest 5.")
        else:
            print("Deletion cancelled.")
    
    def _view_file_content(self) -> None:
        try:
            file_num = UserInputHandler.get_number_input(
                f"Enter file number to view (1-{len(self.log_files)}): ",
                min_val=1, max_val=len(self.log_files)
            )
            
            if file_num is None:
                return
            
            log_file = self.log_files[file_num - 1]
            self._display_file_content(log_file)
            
        except (ValueError, IndexError):
            print("Invalid file number.")
    
    def _delete_file_safely(self, log_file: LogFileInfo) -> bool:
        try:
            DirectoryManager.remove_file(log_file.filename)
            print(f"✓ Deleted: {log_file.filename}")
            return True
        except OSError as e:
            print(f"✗ Error deleting {log_file.filename}: {e}")
            return False
    
    def _display_file_content(self, log_file: LogFileInfo) -> None:
        try:
            print(f"\nContent of '{log_file.filename}':")
            print("="*80)
            
            with open(log_file.filename, 'r', encoding='utf-8') as f:
                content = f.read()
                print(content)
            
            print("="*80)
            
        except OSError as e:
            print(f"Error reading file: {e}")
    
    def _refresh_log_files_if_needed(self, choice: str) -> None:
        if choice in ['1', '2', '3']:
            self.log_files = self._discover_log_files()


class LogFileAnalyzer:
    @staticmethod
    def analyze_log_files(log_files: List[LogFileInfo]) -> dict:
        if not log_files:
            return {'total_files': 0, 'total_size': 0, 'oldest_file': None, 'newest_file': None}
        
        total_size = sum(log_file.size for log_file in log_files)
        oldest_file = min(log_files, key=lambda x: x.modification_time)
        newest_file = max(log_files, key=lambda x: x.modification_time)
        
        return {
            'total_files': len(log_files),
            'total_size': total_size,
            'total_size_formatted': LogFileAnalyzer._format_size(total_size),
            'oldest_file': oldest_file,
            'newest_file': newest_file,
            'average_size': total_size // len(log_files) if log_files else 0
        }
    
    @staticmethod
    def _format_size(size_bytes: int) -> str:
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    @staticmethod
    def suggest_cleanup_strategy(analysis: dict) -> str:
        total_files = analysis['total_files']
        
        if total_files == 0:
            return "No log files found."
        elif total_files <= 3:
            return "Few log files. No cleanup needed."
        elif total_files <= 10:
            return "Moderate number of log files. Consider keeping latest 5."
        else:
            return "Many log files found. Recommend keeping only latest 5 and deleting the rest."


class LogFileOperations:
    @staticmethod
    def batch_delete_by_pattern(pattern: str, keep_count: int = 0) -> Tuple[int, int]:
        files = DirectoryManager.find_files_by_pattern(pattern)
        files.sort(key=DirectoryManager.get_file_modification_time, reverse=True)
        
        files_to_delete = files[keep_count:] if keep_count > 0 else files
        
        deleted_count = 0
        for file_path in files_to_delete:
            try:
                DirectoryManager.remove_file(file_path)
                deleted_count += 1
            except OSError:
                pass
        
        return deleted_count, len(files_to_delete)
    
    @staticmethod
    def get_log_file_statistics() -> dict:
        log_files = [LogFileInfo(path) for path in DirectoryManager.find_files_by_pattern("logs/last_10_rows_*.log")]
        return LogFileAnalyzer.analyze_log_files(log_files)