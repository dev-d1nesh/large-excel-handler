from typing import List, Optional, Tuple
import os
from .file_handler import FileHandler
from .csv_utils import ColumnSelector


class UserInputHandler:
    @staticmethod
    def get_user_choice(prompt: str, valid_choices: List[str]) -> str:
        while True:
            choice = input(prompt).strip().lower()
            if choice in valid_choices:
                return choice
            print(f"Invalid choice. Please enter one of: {', '.join(valid_choices)}")
    
    @staticmethod
    def get_number_input(prompt: str, min_val: int = None, max_val: int = None) -> Optional[int]:
        while True:
            try:
                value = int(input(prompt).strip())
                if min_val is not None and value < min_val:
                    print(f"Please enter a number >= {min_val}")
                    continue
                if max_val is not None and value > max_val:
                    print(f"Please enter a number <= {max_val}")
                    continue
                return value
            except ValueError:
                print("Invalid input. Please enter a number.")
    
    @staticmethod
    def get_yes_no_input(prompt: str) -> bool:
        choice = UserInputHandler.get_user_choice(f"{prompt} (y/n): ", ['y', 'yes', 'n', 'no'])
        return choice in ['y', 'yes']
    
    @staticmethod
    def get_string_input(prompt: str, allow_empty: bool = True) -> str:
        value = input(prompt).strip()
        if not allow_empty and not value:
            return UserInputHandler.get_string_input(prompt, allow_empty)
        return value


class FileSelectionUI:

    @staticmethod
    def select_csv_file(directory: str = ".") -> Optional[str]:
        csv_files = FileHandler.find_csv_files(directory)
        
        if not csv_files:
            return FileSelectionUI._handle_no_csv_files()
        elif len(csv_files) == 1:
            return FileSelectionUI._handle_single_csv_file(csv_files[0])
        else:
            return FileSelectionUI._handle_multiple_csv_files(csv_files)
    
    @staticmethod
    def _handle_no_csv_files() -> Optional[str]:
        print("No CSV files found in current directory.")
        while True:
            file_path = input("Enter the path to your CSV file (or 'back' to return): ").strip()
            if file_path.lower() == 'back':
                return None
            
            if os.path.isdir(file_path):
                return FileSelectionUI.select_csv_file(file_path)
                
            if FileHandler.file_exists(file_path):
                return file_path
            else:
                print("File not found. Please enter a valid file path, directory, or 'back'.")
    
    @staticmethod
    def _handle_single_csv_file(csv_file: str) -> Optional[str]:
        print(f"Found CSV file: {csv_file}")
        choice = UserInputHandler.get_user_choice("Use this file? (y/n/back): ", ['y', 'yes', 'n', 'no', 'back'])
        
        if choice == 'back':
            return None
        elif choice in ['y', 'yes']:
            return csv_file
        else:
            return FileSelectionUI._handle_no_csv_files()
    
    @staticmethod
    def _handle_multiple_csv_files(csv_files: List[str]) -> Optional[str]:
        print("Multiple CSV files found:")
        print("0. Merge all files (Load all)")
        for i, file in enumerate(csv_files, 1):
            print(f"{i}. {file}")
        
        while True:
            choice = input("\nEnter file number, filename, or 'back' to return to menu: ").strip().lower()
            
            if choice == 'back':
                return None
            
            if choice == '0' or choice == 'merge all':
                # Deduce directory from the files we have
                directory = "."
                if csv_files:
                    directory = os.path.dirname(csv_files[0]) or "."
                return f'__MERGE_ALL__:{directory}'
            
            try:
                file_num = int(choice)
                if 1 <= file_num <= len(csv_files):
                    return csv_files[file_num - 1]
                else:
                    print(f"Invalid number. Please enter 0-{len(csv_files)}.")
            except ValueError:
                if choice in [f.lower() for f in csv_files]:
                    for file in csv_files:
                        if file.lower() == choice:
                            return file
                elif choice.endswith('.csv') and FileHandler.file_exists(choice):
                    return choice
                else:
                    print("File not found. Please enter a valid file number, filename, or 'back'.")

    @staticmethod
    def select_second_file(current_file: str, directory: str = ".") -> Optional[str]:
        """Select a second CSV file to merge with the current one."""
        all_files = FileHandler.find_csv_files(directory)
        # Filter out the current file
        current_abs = os.path.abspath(current_file)
        available_files = [f for f in all_files if os.path.abspath(f) != current_abs]
        
        if not available_files:
            print("No other CSV files found to merge with.")
            return None
            
        print("\nSelect file to merge with:")
        for i, file in enumerate(available_files, 1):
            print(f"{i}. {os.path.basename(file)}")
            
        while True:
            choice = input("\nEnter file number, filename, or 'back': ").strip().lower()
            
            if choice == 'back':
                return None
                
            try:
                file_num = int(choice)
                if 1 <= file_num <= len(available_files):
                    return available_files[file_num - 1]
                else:
                    print(f"Invalid number. Please enter 1-{len(available_files)}")
            except ValueError:
                if choice in [os.path.basename(f).lower() for f in available_files]:
                    for file in available_files:
                        if os.path.basename(file).lower() == choice:
                            return file
                else:
                    print("Invalid input.")


class ColumnSelectionUI:
    @staticmethod
    def select_column(headers: List[str], prompt: str = "Enter column number, name, or 'back'") -> Optional[int]:
        print("Available columns:")
        for i, header in enumerate(headers, 1):
            print(f"{i}. {header}")
        
        print("\nYou can enter either:")
        print("- Column number (1, 2, 3, etc.)")
        print("- Column name (exact match)")
        print("- 'back' to return to main menu")
        
        column_input = input(f"{prompt}: ").strip()
        
        if column_input.lower() == 'back':
            return None
        
        column_index = ColumnSelector.parse_column_input(column_input, headers)
        if column_index is None:
            print("Invalid column selection.")
            return None
        
        return column_index
    
    @staticmethod
    def select_multiple_columns(headers: List[str]) -> Optional[List[int]]:
        print("Available columns:")
        for i, header in enumerate(headers, 1):
            print(f"{i}. {header}")
        
        print("\nOptions:")
        print("- Enter column numbers separated by commas (e.g., 1,2,3)")
        print("- Enter 'all' to check all columns")
        print("- Enter 'back' to return to main menu")
        
        column_input = input("Enter your choice: ").strip()
        
        if column_input.lower() == 'back':
            return None
        
        if column_input.lower() == 'all':
            return list(range(len(headers)))
        
        try:
            column_nums = [int(x.strip()) for x in column_input.split(',')]
            columns_to_check = []
            for num in column_nums:
                if 1 <= num <= len(headers):
                    columns_to_check.append(num - 1)
                else:
                    print(f"Invalid column number: {num}")
                    return None
            return columns_to_check
        except ValueError:
            print("Invalid input. Please enter numbers separated by commas.")
            return None


class MenuUI:
    @staticmethod
    def show_main_menu(file_name: str) -> str:
        print(f"\n{'='*50}")
        print(f"Working with: {file_name}")
        print(f"{'='*50}")
        print("\nSelect an option:")
        print("1. Show Total Records")
        print("2. Show Headers")
        print("3. Filter Data")
        print("4. Show Last 10 Rows")
        print("5. Check for Duplicates")
        print("6. Split Large File")
        print("7. Search Data")
        print("8. Manage Log Files")
        print("9. Back to File Selection")
        print("10. Exit")
        print("11. Merge with another file")
        
        return input("Enter your choice (1-11): ").strip()
    
    @staticmethod
    def show_file_selection_menu() -> str:
        print("\nSelect an option:")
        print("1. Try file selection again")
        print("2. Exit")
        
        return input("Enter your choice (1-2): ").strip()
    
    @staticmethod
    def show_split_options_menu() -> str:
        print("\nSplit options:")
        print("1. 50,000 records per file")
        print("2. 100,000 records per file (1 lakh)")
        print("3. 500,000 records per file (5 lakh)")
        print("4. Custom size")
        print("5. Back to main menu")
        
        return input("Enter your choice (1-5): ").strip()
    
    @staticmethod
    def show_log_management_menu() -> str:
        print("\nLog File Management Options:")
        print("1. Delete specific log file")
        print("2. Delete all log files")
        print("3. Delete old log files (keep latest 5)")
        print("4. View log file content")
        print("5. Back to main menu")
        
        return input("Enter your choice (1-5): ").strip()


class DisplayFormatter:
    @staticmethod
    def display_file_info(file_path: str) -> None:
        print(f"\n✓ Selected file: {file_path}")
        print(f"File size: {FileHandler.get_file_size(file_path)} bytes")
    
    @staticmethod
    def display_headers(headers: List[str]) -> None:
        print("Headers: " + " | ".join(headers))
    
    @staticmethod
    def display_count_results(total: int, matches: int, search_description: str) -> None:
        from .csv_utils import StatisticsCalculator
        print(f"\nCount Results:")
        print(f"Total records: {StatisticsCalculator.format_number(total)}")
        print(f"Records matching {search_description}: {StatisticsCalculator.format_number(matches)}")
        percentage = StatisticsCalculator.calculate_percentage(matches, total)
        print(f"Percentage: {StatisticsCalculator.format_percentage(percentage)}")
    
    @staticmethod
    def display_duplicate_results(total: int, unique: int, duplicates: int, column_names: List[str]) -> None:
        from .csv_utils import StatisticsCalculator
        print(f"\nDuplicate check complete!")
        print(f"Total records: {StatisticsCalculator.format_number(total)}")
        print(f"Unique records: {StatisticsCalculator.format_number(unique)}")
        print(f"Duplicate records: {StatisticsCalculator.format_number(duplicates)}")
        print(f"Duplicate check based on columns: {', '.join(column_names)}")
        print(f"Normalization: Case insensitive with whitespace trimming")