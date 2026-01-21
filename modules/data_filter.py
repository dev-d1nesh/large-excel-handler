from typing import List, Tuple, Optional
from .file_handler import FileHandler, FileNameGenerator, DirectoryManager
from .csv_utils import ProgressBar, DataNormalizer, CSVValidator, StatisticsCalculator, InteractiveLoader
from .ui_handler import ColumnSelectionUI, UserInputHandler, DisplayFormatter


class DataFilterCriteria:
    def __init__(self, column_index: int, filter_value: str, is_empty_filter: bool = False):
        self.column_index = column_index
        self.filter_value = filter_value
        self.is_empty_filter = is_empty_filter
    
    def matches_row(self, row: List[str]) -> bool:
        if self.is_empty_filter:
            return self._matches_empty_criteria(row)
        else:
            return self._matches_value_criteria(row)
    
    def _matches_empty_criteria(self, row: List[str]) -> bool:
        if not CSVValidator.validate_row_has_column(row, self.column_index):
            return True
        
        cell_value = CSVValidator.get_cell_value(row, self.column_index)
        return DataNormalizer.is_empty_value(cell_value)
    
    def _matches_value_criteria(self, row: List[str]) -> bool:
        if not CSVValidator.validate_row_has_column(row, self.column_index):
            return False
        
        cell_value = CSVValidator.get_cell_value(row, self.column_index).strip()
        return cell_value == self.filter_value


class FilterCounter:
    def __init__(self, criteria: DataFilterCriteria):
        self.criteria = criteria
        self.match_count = 0
        self.empty_due_to_missing_col = 0
        self.empty_due_to_empty_cell = 0
    
    def count_matches(self, rows: List[List[str]]) -> int:
        self.match_count = 0
        self.empty_due_to_missing_col = 0
        self.empty_due_to_empty_cell = 0
        
        for row in ProgressBar.create_progress_bar(rows, "Counting matches", "rows"):
            if self.criteria.matches_row(row):
                self.match_count += 1
                if self.criteria.is_empty_filter:
                    if not CSVValidator.validate_row_has_column(row, self.criteria.column_index):
                        self.empty_due_to_missing_col += 1
                    else:
                        self.empty_due_to_empty_cell += 1
        
        return self.match_count


class DataFilter:
    def __init__(self, file_path: str, headers: List[str] = None, rows: List[List[str]] = None):
        self.file_path = file_path
        
        # Use preloaded data if provided, otherwise load from file
        if headers is not None and rows is not None:
            self.headers = headers
            self.rows = rows
        else:
            # Fallback to loading from file (for backward compatibility)
            self.headers, self.rows = InteractiveLoader.load_with_progress(
                lambda: FileHandler.read_all_csv_data(file_path),
                "Loading data for filtering"
            )
    
    def filter_data_interactive(self) -> None:
        column_index = ColumnSelectionUI.select_column(self.headers)
        if column_index is None:
            return
        
        column_name = self.headers[column_index]
        
        filter_value = self._get_filter_value(column_name)
        if filter_value is None:
            return
        
        is_empty_filter = (filter_value == "")
        criteria = DataFilterCriteria(column_index, filter_value, is_empty_filter)
        
        self._process_filter(criteria, column_name)
    
    def _get_filter_value(self, column_name: str) -> Optional[str]:
        print(f"\nFilter options for column '{column_name}':")
        print("- Enter a specific value to filter by")
        print("- Leave empty and press Enter to search for null/empty values")
        print("- Enter 'back' to return to main menu")
        
        filter_value = input(f"Enter the value to filter by in '{column_name}': ").strip()
        
        if filter_value.lower() == 'back':
            return None
        
        return filter_value
    
    def _process_filter(self, criteria: DataFilterCriteria, column_name: str) -> None:
        search_description = self._get_search_description(criteria)
        print(f"Searching for {search_description}...")
        
        counter = FilterCounter(criteria)
        match_count = counter.count_matches(self.rows)
        
        DisplayFormatter.display_count_results(len(self.rows), match_count, search_description)
        
        if match_count == 0:
            print("No matching records found.")
            return
        
        if not self._confirm_filtering(match_count):
            return
        
        self._execute_filter_and_save(criteria, column_name, search_description)
    
    def _get_search_description(self, criteria: DataFilterCriteria) -> str:
        if criteria.is_empty_filter:
            return "empty/null values"
        else:
            return f"'{criteria.filter_value}'"
    
    def _confirm_filtering(self, match_count: int) -> bool:
        proceed = UserInputHandler.get_user_choice(
            f"\nProceed to filter and save {StatisticsCalculator.format_number(match_count)} matching records? (y/n/back): ",
            ['y', 'yes', 'n', 'no', 'back']
        )
        
        if proceed == 'back':
            return False
        elif proceed not in ['y', 'yes']:
            print("Filtering cancelled.")
            return False
        
        return True
    
    def _execute_filter_and_save(self, criteria: DataFilterCriteria, column_name: str, search_description: str) -> None:
        filtered_rows = []
        
        print("Filtering data...")
        for row in ProgressBar.create_progress_bar(self.rows, "Filtering rows", "rows"):
            if criteria.matches_row(row):
                filtered_rows.append(row)
        
        output_filename = self._generate_output_filename(column_name, criteria)
        
        self._save_filtered_data(output_filename, filtered_rows)
        
        self._display_completion_message(output_filename, filtered_rows, search_description, column_name)
    
    def _generate_output_filename(self, column_name: str, criteria: DataFilterCriteria) -> str:
        base_name = FileNameGenerator.get_base_name(self.file_path)
        return FileNameGenerator.generate_filtered_filename(
            base_name, column_name, criteria.filter_value, criteria.is_empty_filter
        )
    
    def _save_filtered_data(self, output_filename: str, filtered_rows: List[List[str]]) -> None:
        print("Saving filtered data...")
        
        with ProgressBar.create_progress_bar(filtered_rows, "Writing filtered data", "rows") as pbar:
            FileHandler.write_csv_file(output_filename, self.headers, filtered_rows)
    
    def _display_completion_message(self, output_filename: str, filtered_rows: List[List[str]], 
                                  search_description: str, column_name: str) -> None:
        print(f"\nFiltering complete!")
        print(f"Filtered data saved to: {output_filename}")
        print(f"Total filtered records: {StatisticsCalculator.format_number(len(filtered_rows))}")
        print(f"Search criteria: {search_description} in column '{column_name}'")


class LastRowsFilter:
    def __init__(self, file_path: str, headers: List[str] = None, rows: List[List[str]] = None):
        self.file_path = file_path
        
        # Use preloaded data if provided, otherwise load from file
        if headers is not None and rows is not None:
            self.headers = headers
            self.rows = rows
        else:
            # Fallback to loading from file (for backward compatibility)
            self.headers, self.rows = InteractiveLoader.load_with_progress(
                lambda: FileHandler.read_all_csv_data(file_path),
                "Loading data for last rows display"
            )
    
    def show_last_rows_interactive(self, num_rows: int = 10) -> None:
        filter_choice = UserInputHandler.get_user_choice(
            "\nDo you want to filter the data before showing last 10 rows? (y/n/back): ",
            ['y', 'yes', 'n', 'no', 'back']
        )
        
        if filter_choice == 'back':
            return
        
        if filter_choice in ['y', 'yes']:
            self._show_filtered_last_rows(num_rows)
        else:
            self._show_unfiltered_last_rows(num_rows)
    
    def _show_filtered_last_rows(self, num_rows: int) -> None:
        column_index = ColumnSelectionUI.select_column(self.headers)
        if column_index is None:
            return
        
        column_name = self.headers[column_index]
        filter_value = input(f"Enter the value to filter by in '{column_name}' (or 'back' to return): ").strip()
        
        if filter_value.lower() == 'back':
            return
        
        criteria = DataFilterCriteria(column_index, filter_value, False)
        filtered_rows = self._filter_rows(criteria)
        
        if not filtered_rows:
            print("No matching records found.")
            return
        
        rows_to_show = filtered_rows[-num_rows:] if len(filtered_rows) > num_rows else filtered_rows
        print(f"\nShowing last {len(rows_to_show)} rows from {len(filtered_rows)} filtered records:")
        
        self._display_rows_with_numbers(rows_to_show, len(self.rows), True)
    
    def _show_unfiltered_last_rows(self, num_rows: int) -> None:
        rows_to_show = self.rows[-num_rows:] if len(self.rows) > num_rows else self.rows
        print(f"\nShowing last {len(rows_to_show)} rows from {len(self.rows)} total records:")
        
        self._display_rows_with_numbers(rows_to_show, len(self.rows), False)
    
    def _filter_rows(self, criteria: DataFilterCriteria) -> List[List[str]]:
        filtered_rows = []
        print("Filtering data...")
        
        for row in ProgressBar.create_progress_bar(self.rows, "Filtering rows", "rows"):
            if criteria.matches_row(row):
                filtered_rows.append(row)
        
        return filtered_rows
    
    def _display_rows_with_numbers(self, rows_to_show: List[List[str]], total_rows: int, is_filtered: bool) -> None:
        if len(self.headers) > 5:
            self._save_to_log_file(rows_to_show, total_rows, is_filtered)
        else:
            self._display_in_console(rows_to_show, total_rows)
    
    def _save_to_log_file(self, rows_to_show: List[List[str]], total_rows: int, is_filtered: bool) -> None:
        from datetime import datetime
        import os
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = FileNameGenerator.get_base_name(self.file_path)
        log_filename = f"last_10_rows_{base_filename}_{timestamp}.log"
        log_path = os.path.join("logs", log_filename)
        
        # Ensure logs directory exists
        DirectoryManager.create_directory("logs")
        
        with open(log_path, 'w', encoding='utf-8') as log_file:
            self._write_log_content(log_file, rows_to_show, total_rows, is_filtered)
        
        print(f"\nData has {len(self.headers)} columns (>5). Saved to log file for better readability.")
        print(f"Log file created: {log_path}")
        print(f"Full path: {os.path.abspath(log_path)}")
        print(f"Records saved: {len(rows_to_show)}")
        
        # Show a console preview of first 5 columns
        self._show_console_preview(rows_to_show, total_rows)
        
        # Prompt user for log file deletion
        self._prompt_for_log_deletion(log_path)
    
    def _write_log_content(self, log_file, rows_to_show: List[List[str]], total_rows: int, is_filtered: bool) -> None:
        from datetime import datetime
        from .csv_utils import RowFormatter
        
        log_file.write(f"Last 10 Rows Report\n")
        log_file.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        log_file.write(f"Source File: {self.file_path}\n")
        
        if is_filtered:
            log_file.write(f"Filter Applied\n")
        else:
            log_file.write(f"No filter applied\n")
        
        log_file.write(f"Showing last {len(rows_to_show)} rows\n")
        log_file.write("=" * 120 + "\n\n")
        
        # Calculate row numbers for display
        start_row_num = total_rows - len(rows_to_show) + 2
        rows_with_numbers = [(start_row_num + i, row) for i, row in enumerate(rows_to_show)]
        
        # Calculate column widths including Excel Row column
        row_num_width = max(len("Excel Row"), len(str(max(row_num for row_num, _ in rows_with_numbers))) if rows_with_numbers else 9)
        col_widths = [row_num_width]
        
        for i, header in enumerate(self.headers):
            max_width = len(header)
            for _, row in rows_with_numbers:
                if i < len(row):
                    cell_width = len(str(row[i]))
                    max_width = max(max_width, cell_width)
            col_widths.append(max(10, max_width))
        
        # Write table header
        header_parts = [f"{'Excel Row':<{col_widths[0]}}"]
        for i, header in enumerate(self.headers):
            header_parts.append(f"{header:<{col_widths[i+1]}}")
        log_file.write("| " + " | ".join(header_parts) + " |\n")
        
        # Write separator
        separator = RowFormatter.create_table_separator(col_widths)
        log_file.write(separator + "\n")
        
        # Write data rows
        for row_num, row in rows_with_numbers:
            data_parts = [f"{row_num:<{col_widths[0]}}"]
            for i, header in enumerate(self.headers):
                if i < len(row):
                    cell_value = str(row[i])
                else:
                    cell_value = ""
                data_parts.append(f"{cell_value:<{col_widths[i+1]}}")
            log_file.write("| " + " | ".join(data_parts) + " |\n")
        
        log_file.write("=" * sum(col_widths + [3 * len(col_widths) + 1]) + "\n")
    
    def _show_console_preview(self, rows_to_show: List[List[str]], total_rows: int) -> None:
        """Show a preview of the first 5 columns in console"""
        from .csv_utils import RowFormatter
        
        print(f"\nQuick preview (first 5 columns + Excel Row):")
        preview_headers = self.headers[:5]
        
        # Calculate row numbers for display
        start_row_num = total_rows - len(rows_to_show) + 2
        rows_with_numbers = [(start_row_num + i, row) for i, row in enumerate(rows_to_show)]
        
        # Calculate column widths for preview (including Excel Row column)
        row_num_width = max(len("Excel Row"), len(str(max(row_num for row_num, _ in rows_with_numbers))) if rows_with_numbers else 9)
        col_widths = [max(8, min(12, row_num_width))]
        
        for i in range(5):
            if i < len(self.headers):
                max_width = len(self.headers[i])
                for _, row in rows_with_numbers:
                    if i < len(row):
                        cell_width = len(str(row[i]))
                        max_width = max(max_width, cell_width)
                col_widths.append(max(8, min(20, max_width)))
        
        # Print preview headers (including Excel Row)
        header_parts = [f"{'Excel Row':<{col_widths[0]}}"]
        for i, header in enumerate(preview_headers):
            header_parts.append(f"{header:<{col_widths[i+1]}}")
        
        total_width = sum(col_widths) + (len(col_widths) - 1) * 3 + 4
        print("=" * total_width)
        print("| " + " | ".join(header_parts) + " |")
        print(RowFormatter.create_table_separator(col_widths))
        
        # Print preview data rows
        for row_num, row in rows_with_numbers:
            data_parts = [f"{row_num:<{col_widths[0]}}"]
            for i in range(5):
                if i < len(self.headers) and i < len(row):
                    cell_value = str(row[i])
                    if len(cell_value) > col_widths[i+1]:
                        cell_value = cell_value[:col_widths[i+1]-3] + "..."
                else:
                    cell_value = ""
                data_parts.append(f"{cell_value:<{col_widths[i+1]}}")
            print("| " + " | ".join(data_parts) + " |")
        
        print("=" * total_width)
        print(f"... and {len(self.headers) - 5} more columns (see log file for complete data)")
    
    def _display_in_console(self, rows_to_show: List[List[str]], total_rows: int) -> None:
        from .csv_utils import RowFormatter
        
        start_row_num = total_rows - len(rows_to_show) + 2
        rows_with_numbers = [(start_row_num + i, row) for i, row in enumerate(rows_to_show)]
        
        row_num_width = max(len("Excel Row"), len(str(max(row_num for row_num, _ in rows_with_numbers))))
        col_widths = [max(8, min(12, row_num_width))]
        
        for i, header in enumerate(self.headers):
            max_width = len(header)
            for _, row in rows_with_numbers:
                if i < len(row):
                    cell_width = len(str(row[i]))
                    max_width = max(max_width, cell_width)
            col_widths.append(max(8, min(30, max_width)))
        
        total_width = sum(col_widths) + (len(col_widths) - 1) * 3 + 4
        
        print("\n" + "=" * total_width)
        
        header_parts = [f"{'Excel Row':<{col_widths[0]}}"]
        for i, header in enumerate(self.headers):
            header_parts.append(f"{header:<{col_widths[i+1]}}")
        print("| " + " | ".join(header_parts) + " |")
        
        print(RowFormatter.create_table_separator(col_widths))
        
        for row_num, row in rows_with_numbers:
            data_parts = [f"{row_num:<{col_widths[0]}}"]
            for i, header in enumerate(self.headers):
                if i < len(row):
                    cell_value = str(row[i])
                    if len(cell_value) > col_widths[i+1]:
                        cell_value = cell_value[:col_widths[i+1]-3] + "..."
                else:
                    cell_value = ""
                data_parts.append(f"{cell_value:<{col_widths[i+1]}}")
            print("| " + " | ".join(data_parts) + " |")
        
        print("=" * total_width)
    
    def _prompt_for_log_deletion(self, log_path: str) -> None:
        """Prompt user for log file deletion with Enter defaulting to yes"""
        import os
        
        print(f"\nWould you like to delete the log file '{log_path}'?")
        choice = input("Press Enter to delete (or type 'n' and press Enter to keep): ").strip().lower()
        
        if choice == 'n':
            print(f"Log file kept: {log_path}")
        else:
            try:
                os.remove(log_path)
                print(f"Log file deleted: {log_path}")
            except OSError as e:
                print(f"Error deleting log file: {e}")
                print(f"Log file remains at: {log_path}")