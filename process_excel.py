import os
import argparse
from modules.file_handler import FileHandler, FileNameGenerator
from modules.csv_utils import InteractiveLoader
from modules.ui_handler import FileSelectionUI, MenuUI, DisplayFormatter
from modules.data_filter import DataFilter, LastRowsFilter
from modules.duplicate_checker import DuplicateChecker
from modules.file_splitter import FileSplitter
from modules.log_manager import LogFileManager
from modules.search_engine import SearchEngine


class CSVProcessor:

    def __init__(self, directory: str = "."):
        self.data_directory = directory
        self.current_file_path = None
        self.headers = None
        self.rows = None
        self.total_records = 0
    
    def run(self):
        """Main function with menu system."""
        print("==================")
        print("CSV File Processor")
        print("==================")
        
        while True:
            self.current_file_path = self._select_file()
            
            if self.current_file_path is None:
                if not self._handle_no_file_selected():
                    break
                continue
            
            # Load data once after file selection
            if not self._load_data():
                continue
            
            DisplayFormatter.display_file_info(self.current_file_path)
            self._display_data_summary()
            
            while True:
                choice = MenuUI.show_main_menu(os.path.basename(self.current_file_path))
                
                if not self._handle_menu_choice(choice):
                    break
    
    def _select_file(self):
        """Select a CSV file to work with."""
        selection = FileSelectionUI.select_csv_file(self.data_directory)
        
        if selection and selection.startswith('__MERGE_ALL__'):
            # Extract directory if present
            parts = selection.split(':', 1)
            if len(parts) > 1:
                self.data_directory = parts[1]
            return self._handle_merge_all_files()
        
        if selection:
            file_dir = os.path.dirname(selection)
            if file_dir and file_dir != self.data_directory:
                 self.data_directory = file_dir

        return selection

    def _handle_merge_all_files(self):
        """Merge all files in the directory and select the result."""
        all_files = FileHandler.find_csv_files(self.data_directory)

        
        print(f"Merging {len(all_files)} files...")
        
        # Output file
        output_file = FileNameGenerator.generate_timestamped_filename("combined_dataset", "merged")
        output_path = os.path.join(self.data_directory, output_file)
        
        try:
            FileHandler.merge_multiple_files(all_files, output_path)
            print(f"✓ All files merged successfully!")
            print(f"Created: {output_path}")
            return output_path
        except ValueError as e:
            print(f"✗ Merge failed: {e}")
            return None
    
    def _load_data(self):
        """Load CSV data with interactive progress display."""
        try:
            print(f"\nLoading CSV file: {os.path.basename(self.current_file_path)}")
            
            # Load data with interactive loader
            self.headers, self.rows = InteractiveLoader.load_with_progress(
                lambda: FileHandler.read_all_csv_data(self.current_file_path),
                "Loading CSV data"
            )
            
            self.total_records = len(self.rows)
            print(f"✓ Data loaded successfully!")
            return True
            
        except Exception as e:
            print(f"✗ Error loading file: {e}")
            print("Please select a different file or check the file format.")
            
            # Reset data state
            self.headers = None
            self.rows = None
            self.total_records = 0
            return False
    
    def _display_data_summary(self):
        """Display a summary of the loaded data."""
        print(f"\n📊 Data Summary:")
        print(f"   • Total records: {self.total_records:,}")
        print(f"   • Columns: {len(self.headers)}")
        print(f"   • Headers: {', '.join(self.headers[:5])}" + ("..." if len(self.headers) > 5 else ""))
    
    def _handle_no_file_selected(self):
        """Handle case when no file is selected."""
        choice = MenuUI.show_file_selection_menu()
        
        if choice == '1':
            return True
        elif choice == '2':
            print("Goodbye!")
            return False
        else:
            print("Invalid choice. Please enter 1 or 2.")
            return True
    
    def _handle_menu_choice(self, choice):
        """Handle the main menu choice and return whether to continue."""
        try:
            if choice == '1':
                self._show_total_records()
            elif choice == '2':
                self._show_headers()
            elif choice == '3':
                self._filter_data()
            elif choice == '4':
                self._show_last_10_rows()
            elif choice == '5':
                self._check_duplicates()
            elif choice == '6':
                self._split_large_file()
            elif choice == '7':
                self._search_data()
            elif choice == '8':
                self._manage_log_files()
            elif choice == '9':
                return False
            elif choice == '10':
                print("Goodbye!")
                exit()
            elif choice == '11':
                self._merge_files()
            else:
                print("Invalid choice. Please enter 1-11.")
            
            return True
            
        except Exception as e:
            print(f"Error: {e}")
            return True
    
    def _show_total_records(self):
        """Show total number of records (using preloaded data)."""
        print(f"Total records (excluding header): {self.total_records:,}")
        print(f"✓ Data already loaded - instant response!")
    
    def _show_headers(self):
        """Print all headers separated by | (using preloaded data)."""
        DisplayFormatter.display_headers(self.headers)
        print(f"✓ Data already loaded - instant response!")
    
    def _filter_data(self):
        """Filter data by column and value, save to new CSV file."""
        try:
            # Use preloaded data - no loading required!
            data_filter = DataFilter(self.current_file_path, self.headers, self.rows)
            data_filter.filter_data_interactive()
        except Exception as e:
            print(f"Error processing file: {e}")
    
    def _show_last_10_rows(self):
        """Show last 10 rows with optional filtering."""
        try:
            # Use preloaded data - no loading required!
            last_rows_filter = LastRowsFilter(self.current_file_path, self.headers, self.rows)
            last_rows_filter.show_last_rows_interactive()
        except Exception as e:
            print(f"Error processing file: {e}")
    
    def _check_duplicates(self):
        """Check for duplicate records and separate them from unique records."""
        try:
            # Use preloaded data - no loading required!
            duplicate_checker = DuplicateChecker(self.current_file_path, self.headers, self.rows)
            duplicate_checker.check_duplicates_interactive()
        except Exception as e:
            print(f"Error checking duplicates: {e}")
    
    def _split_large_file(self):
        """Split large CSV file into smaller chunks and save in a new folder."""
        try:
            # Use preloaded data - no loading required!
            file_splitter = FileSplitter(self.current_file_path, self.headers, self.rows)
            file_splitter.split_file_interactive()
        except Exception as e:
            print(f"Error splitting file: {e}")
    
    def _search_data(self):
        """Search data with various search options."""
        try:
            # Use preloaded data - no loading required!
            search_engine = SearchEngine(self.current_file_path, self.headers, self.rows)
            search_engine.search_interactive()
        except Exception as e:
            print(f"Error searching data: {e}")
    
    def _manage_log_files(self):
        """Manage and remove log files."""
        try:
            log_manager = LogFileManager()
            log_manager.manage_logs_interactive()
        except Exception as e:
            print(f"Error managing log files: {e}")

    def _merge_files(self):
        """Merge current file with another CSV file."""
        try:
            # Select second file
            second_file = FileSelectionUI.select_second_file(self.current_file_path, self.data_directory)
            
            if not second_file:
                return
                
            print(f"\nMerging {os.path.basename(self.current_file_path)}")
            print(f"with {os.path.basename(second_file)}")
            
            # Generate output filename
            base_name = FileNameGenerator.get_base_name(self.current_file_path)
            output_file = FileNameGenerator.generate_timestamped_filename(base_name, "merged")
            dir_path = os.path.dirname(self.current_file_path)
            output_path = os.path.join(dir_path, output_file)
            
            print("Processing...")
            try:
                FileHandler.merge_files(self.current_file_path, second_file, output_path)
                print(f"✓ Files merged successfully!")
                print(f"Created: {output_path}")
                
                # Ask if user wants to switch to the new file
                from modules.ui_handler import UserInputHandler
                if UserInputHandler.get_yes_no_input("Do you want to switch to the merged file?"):
                    self.current_file_path = output_path
                    self._load_data()
                        
            except ValueError as ve:
                print(f"✗ Merge failed: {ve}")
                
        except Exception as e:
            print(f"Error during merge: {e}")


def main():
    """Entry point for the CSV processor application."""
    parser = argparse.ArgumentParser(description="Process large CSV files.")
    parser.add_argument("-d", "--directory", default=".", help="Directory containing CSV files (default: current directory)")
    args = parser.parse_args()
    
    processor = CSVProcessor(args.directory)
    processor.run()


if __name__ == "__main__":
    main()