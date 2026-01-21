"""
CSV Handler Modules Package

This package contains all the modular components for the CSV Handler application,
organized following SOLID principles and DRY practices.

Modules:
- file_handler: File I/O operations and CSV handling
- csv_utils: CSV processing utilities and helpers
- ui_handler: User interface components and input handling
- data_filter: Data filtering and last rows display functionality
- duplicate_checker: Duplicate detection and removal
- file_splitter: File splitting operations
- log_manager: Log file management
"""

# Import key classes for easier access
from .file_handler import FileHandler, FileNameGenerator, DirectoryManager
from .csv_utils import ProgressBar, ColumnSelector, DataNormalizer, RowFormatter, StatisticsCalculator
from .ui_handler import FileSelectionUI, MenuUI, DisplayFormatter, UserInputHandler, ColumnSelectionUI
from .data_filter import DataFilter, LastRowsFilter
from .duplicate_checker import DuplicateChecker
from .file_splitter import FileSplitter
from .log_manager import LogFileManager

__version__ = "1.0.0"
__author__ = "CSV Handler Team"

__all__ = [
    # File operations
    'FileHandler',
    'FileNameGenerator', 
    'DirectoryManager',
    
    # CSV utilities
    'ProgressBar',
    'ColumnSelector',
    'DataNormalizer',
    'RowFormatter',
    'StatisticsCalculator',
    
    # UI components
    'FileSelectionUI',
    'MenuUI',
    'DisplayFormatter',
    'UserInputHandler',
    'ColumnSelectionUI',
    
    # Core functionality
    'DataFilter',
    'LastRowsFilter',
    'DuplicateChecker',
    'FileSplitter',
    'LogFileManager',
]