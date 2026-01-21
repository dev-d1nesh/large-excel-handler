from typing import List, Dict, Optional
from .file_handler import FileHandler, FileNameGenerator, DirectoryManager
from .csv_utils import ProgressBar, StatisticsCalculator
from .ui_handler import ColumnSelectionUI, UserInputHandler
from datetime import datetime
import os


class SearchCriteria:
    """Represents search criteria and matching logic"""
    
    def __init__(self, search_value: str):
        self.search_value = search_value
        # Automatically detect if it's multi-value (contains comma)
        self.is_multi_value = ',' in search_value and search_value.count(',') > 0
        
        if self.is_multi_value:
            self.search_values = self._parse_multiple_values()
            self.normalized_search_values = self._normalize_multiple_values()
        else:
            self.normalized_search_value = self._normalize_search_value()
    
    def _parse_multiple_values(self) -> List[str]:
        """Parse comma-separated values"""
        values = [value.strip() for value in self.search_value.split(',')]
        return [value for value in values if value]  # Remove empty values
    
    def _normalize_search_value(self) -> str:
        """Normalize search value (always case-insensitive)"""
        return self.search_value.lower().strip()
    
    def _normalize_multiple_values(self) -> List[str]:
        """Normalize multiple search values (always case-insensitive)"""
        return [value.lower().strip() for value in self.search_values]
    
    def matches_value(self, cell_value: str) -> bool:
        """Check if a cell value matches the search criteria (case-insensitive contains search)"""
        normalized_cell = cell_value.lower().strip()
        
        if self.is_multi_value:
            # Multi-value: cell contains ANY of the search values
            return any(search_val in normalized_cell for search_val in self.normalized_search_values)
        else:
            # Single value: cell contains the search value
            return self.normalized_search_value in normalized_cell


class SearchResult:
    """Represents a single search result"""
    
    def __init__(self, row_number: int, column_index: int, column_name: str, 
                 matched_value: str, full_row: List[str]):
        self.row_number = row_number
        self.column_index = column_index
        self.column_name = column_name
        self.matched_value = matched_value
        self.full_row = full_row


class SearchResultCollection:
    """Collection of search results with statistics"""
    
    def __init__(self):
        self.results: List[SearchResult] = []
        self.total_matches = 0
        self.unique_rows = set()
        self.column_match_counts: Dict[str, int] = {}
    
    def add_result(self, result: SearchResult):
        """Add a search result to the collection"""
        self.results.append(result)
        self.total_matches += 1
        self.unique_rows.add(result.row_number)
        
        if result.column_name in self.column_match_counts:
            self.column_match_counts[result.column_name] += 1
        else:
            self.column_match_counts[result.column_name] = 1
    
    def get_unique_rows(self) -> List[List[str]]:
        """Get unique rows that contain matches"""
        unique_row_data = {}
        for result in self.results:
            if result.row_number not in unique_row_data:
                unique_row_data[result.row_number] = result.full_row
        
        return [unique_row_data[row_num] for row_num in sorted(unique_row_data.keys())]


class SearchEngine:
    """Main search engine for CSV data"""
    
    def __init__(self, file_path: str, headers: List[str], rows: List[List[str]]):
        self.file_path = file_path
        self.headers = headers
        self.rows = rows
    
    def search_interactive(self) -> None:
        """Interactive search interface"""
        print("\n🔍 CSV Search Engine")
        print("=" * 50)
        
        # Get search scope
        search_scope = self._get_search_scope()
        if search_scope is None:
            return
        
        # Get search value
        search_value = self._get_search_value()
        if search_value is None:
            return
        
        # Create search criteria (automatically detects single vs multi-value)
        criteria = SearchCriteria(search_value)
        
        # Perform search
        results = self._perform_search(search_scope, criteria)
        
        # Display and handle results
        self._handle_search_results(results, criteria, search_scope)
    
    def _get_search_scope(self) -> Optional[Dict]:
        """Get search scope (which columns to search)"""
        print("\nSearch Scope Options:")
        print("1. Search in specific column")
        print("2. Search in all columns")
        print("3. Search in multiple columns")
        print("4. Back to main menu")
        
        choice = UserInputHandler.get_user_choice(
            "Enter your choice (1-4): ",
            ['1', '2', '3', '4']
        )
        
        if choice == '4':
            return None
        elif choice == '1':
            column_index = ColumnSelectionUI.select_column(self.headers, "Select column to search")
            if column_index is None:
                return None
            return {
                'type': 'single',
                'columns': [column_index],
                'description': f"column '{self.headers[column_index]}'"
            }
        elif choice == '2':
            return {
                'type': 'all',
                'columns': list(range(len(self.headers))),
                'description': "all columns"
            }
        elif choice == '3':
            column_indices = ColumnSelectionUI.select_multiple_columns(self.headers)
            if column_indices is None:
                return None
            column_names = [self.headers[i] for i in column_indices]
            return {
                'type': 'multiple',
                'columns': column_indices,
                'description': f"columns: {', '.join(column_names)}"
            }
        
        return None
    
    
    def _get_search_value(self) -> Optional[str]:
        """Get search value from user"""
        print("\nSearch Options:")
        print("1. Single value search (finds cells containing your text)")
        print("2. Multiple values search (comma-separated, finds cells containing ANY of your values)")
        print("3. Back to main menu")
        
        choice = UserInputHandler.get_user_choice(
            "Enter your choice (1-3): ",
            ['1', '2', '3']
        )
        
        if choice == '3':
            return None
        elif choice == '1':
            print("\nEnter search value:")
            print("💡 This will find all cells containing your search text (case-insensitive)")
            search_value = input("Search value (or 'back' to go back): ").strip()
        elif choice == '2':
            print("\nEnter comma-separated values:")
            print("💡 Example: IT,Finance,HR (finds cells containing ANY of these values)")
            search_value = input("Search values (or 'back' to go back): ").strip()
        else:
            return None
            
        if search_value.lower() == 'back':
            return None
        
        if not search_value:
            print("⚠️  Search value cannot be empty")
            return None
        
        # Validate multi-value inputs (if contains comma)
        if ',' in search_value:
            values = [v.strip() for v in search_value.split(',')]
            values = [v for v in values if v]  # Remove empty values
            if not values:
                print("⚠️  Please provide at least one non-empty value")
                return None
            print(f"✓ Parsed {len(values)} search values: {values}")
        
        return search_value
    
    
    def _perform_search(self, search_scope: Dict, criteria: SearchCriteria) -> SearchResultCollection:
        """Perform the actual search"""
        print(f"\n🔍 Searching in {search_scope['description']}...")
        search_type_desc = "Multiple values (contains)" if criteria.is_multi_value else "Single value (contains)"
        print(f"   Search type: {search_type_desc}")
        
        if criteria.is_multi_value:
            print(f"   Search values: {criteria.search_values}")
            print(f"   Total values: {len(criteria.search_values)}")
        else:
            print(f"   Search value: '{criteria.search_value}'")
        
        print(f"   Case sensitive: No (always case-insensitive)")
        
        results = SearchResultCollection()
        columns_to_search = search_scope['columns']
        
        # Search with progress bar
        for row_index, row in enumerate(ProgressBar.create_progress_bar(self.rows, "Searching records", "rows")):
            excel_row_number = row_index + 2  # Excel row numbering (header is row 1)
            
            for col_index in columns_to_search:
                if col_index < len(row):
                    cell_value = row[col_index]
                    if criteria.matches_value(cell_value):
                        result = SearchResult(
                            row_number=excel_row_number,
                            column_index=col_index,
                            column_name=self.headers[col_index],
                            matched_value=cell_value,
                            full_row=row
                        )
                        results.add_result(result)
        
        return results
    
    def _handle_search_results(self, results: SearchResultCollection, criteria: SearchCriteria, 
                             search_scope: Dict) -> None:
        """Handle and display search results"""
        if results.total_matches == 0:
            print("\n❌ No matches found")
            return
        
        # Display summary
        self._display_search_summary(results)
        
        # Ask user what to do with results
        self._handle_results_action(results, criteria, search_scope)
    
    def _display_search_summary(self, results: SearchResultCollection) -> None:
        """Display search results summary"""
        print(f"\n✅ Search completed!")
        print(f"   Total matches: {StatisticsCalculator.format_number(results.total_matches)}")
        print(f"   Unique rows with matches: {StatisticsCalculator.format_number(len(results.unique_rows))}")
        print(f"   Total rows searched: {StatisticsCalculator.format_number(len(self.rows))}")
        
        match_percentage = StatisticsCalculator.calculate_percentage(len(results.unique_rows), len(self.rows))
        print(f"   Match percentage: {StatisticsCalculator.format_percentage(match_percentage)}")
        
        if len(results.column_match_counts) > 1:
            print(f"\n📊 Matches by column:")
            for column, count in sorted(results.column_match_counts.items()):
                print(f"   • {column}: {StatisticsCalculator.format_number(count)}")
    
    def _handle_results_action(self, results: SearchResultCollection, criteria: SearchCriteria, search_scope: Dict) -> None:
        """Handle user actions on search results"""
        print(f"\nWhat would you like to do with the search results?")
        print("1. View results in console (first 20 matches)")
        print("2. Save all results to log file")
        print("3. Save matching rows to new CSV file")
        print("4. Back to main menu")
        
        choice = UserInputHandler.get_user_choice(
            "Enter your choice (1-4): ",
            ['1', '2', '3', '4']
        )
        
        if choice == '1':
            self._display_results_in_console(results)
        elif choice == '2':
            self._save_results_to_log(results, criteria, search_scope)
        elif choice == '3':
            self._save_results_to_csv(results, criteria)
        # Choice 4 just returns to menu
    
    def _display_results_in_console(self, results: SearchResultCollection) -> None:
        """Display results in console (limited)"""
        print(f"\n📋 Search Results (showing first 20 matches):")
        print("=" * 80)
        
        displayed = 0
        max_display = 20
        
        for result in results.results:
            if displayed >= max_display:
                break
            
            print(f"\nMatch {displayed + 1}:")
            print(f"  Row: {result.row_number}")
            print(f"  Column: {result.column_name}")
            print(f"  Matched Value: '{result.matched_value}'")
            
            # Show full row if not too many columns
            if len(self.headers) <= 8:
                print(f"  Full Row: {' | '.join(result.full_row)}")
            else:
                print(f"  Full Row: {' | '.join(result.full_row[:5])}... (and {len(result.full_row)-5} more columns)")
            
            displayed += 1
        
        if results.total_matches > max_display:
            print(f"\n... and {results.total_matches - max_display} more matches")
            print("💡 Use option 2 or 3 to see all results")
    
    def _save_results_to_log(self, results: SearchResultCollection, criteria: SearchCriteria,
                           search_scope: Dict) -> None:
        """Save search results to a log file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = FileNameGenerator.get_base_name(self.file_path)
        log_filename = f"search_results_{base_filename}_{timestamp}.log"
        log_path = os.path.join("logs", log_filename)
        
        # Ensure logs directory exists
        DirectoryManager.create_directory("logs")
        
        try:
            with open(log_path, 'w', encoding='utf-8') as log_file:
                self._write_search_log(log_file, results, criteria, search_scope)
            
            print(f"\n✅ Search results saved to log file!")
            print(f"   File: {log_path}")
            print(f"   Full path: {os.path.abspath(log_path)}")
            print(f"   Total matches logged: {StatisticsCalculator.format_number(results.total_matches)}")
            
            # Prompt for log file deletion
            self._prompt_for_log_deletion(log_path)
            
        except Exception as e:
            print(f"❌ Error saving log file: {e}")
    
    def _write_search_log(self, log_file, results: SearchResultCollection, criteria: SearchCriteria,
                        search_scope: Dict) -> None:
        """Write search results to log file"""
        log_file.write(f"CSV Search Results\n")
        log_file.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        log_file.write(f"Source File: {self.file_path}\n")
        log_file.write(f"Search Scope: {search_scope['description']}\n")
        search_type_desc = "Multiple values (contains)" if criteria.is_multi_value else "Single value (contains)"
        log_file.write(f"Search Type: {search_type_desc}\n")
        
        if criteria.is_multi_value:
            log_file.write(f"Search Values: {criteria.search_values}\n")
            log_file.write(f"Total Values: {len(criteria.search_values)}\n")
        else:
            log_file.write(f"Search Value: '{criteria.search_value}'\n")
        
        log_file.write(f"Case Sensitive: No (always case-insensitive)\n")
        log_file.write("=" * 80 + "\n\n")
        
        # Summary
        log_file.write(f"SEARCH SUMMARY\n")
        log_file.write(f"Total matches: {StatisticsCalculator.format_number(results.total_matches)}\n")
        log_file.write(f"Unique rows with matches: {StatisticsCalculator.format_number(len(results.unique_rows))}\n")
        log_file.write(f"Total rows searched: {StatisticsCalculator.format_number(len(self.rows))}\n")
        
        if len(results.column_match_counts) > 1:
            log_file.write(f"\nMatches by column:\n")
            for column, count in sorted(results.column_match_counts.items()):
                log_file.write(f"  • {column}: {StatisticsCalculator.format_number(count)}\n")
        
        log_file.write("\n" + "=" * 80 + "\n\n")
        
        # Detailed results
        log_file.write(f"DETAILED SEARCH RESULTS\n")
        log_file.write("=" * 80 + "\n\n")
        
        # Calculate column widths
        row_num_width = max(len("Row"), len(str(max(r.row_number for r in results.results))))
        col_name_width = max(len("Column"), max(len(r.column_name) for r in results.results))
        
        # Header
        log_file.write(f"{'Row':<{row_num_width}} | {'Column':<{col_name_width}} | Matched Value\n")
        log_file.write("-" * (row_num_width + col_name_width + 20) + "\n")
        
        # Results
        for i, result in enumerate(results.results, 1):
            log_file.write(f"{result.row_number:<{row_num_width}} | ")
            log_file.write(f"{result.column_name:<{col_name_width}} | ")
            log_file.write(f"'{result.matched_value}'\n")
            
            # Every 100 results, add a separator
            if i % 100 == 0:
                log_file.write("-" * 40 + f" {i} matches " + "-" * 40 + "\n")
        
        # Full rows section
        if len(self.headers) <= 10:  # Only show full rows if not too many columns
            log_file.write("\n\n" + "=" * 80 + "\n")
            log_file.write("COMPLETE MATCHING ROWS\n")
            log_file.write("=" * 80 + "\n\n")
            
            # Header
            headers_line = " | ".join(f"{'Row':<6}") + " | " + " | ".join(self.headers)
            log_file.write(headers_line + "\n")
            log_file.write("-" * len(headers_line) + "\n")
            
            # Unique rows with matches
            unique_rows = results.get_unique_rows()
            row_numbers = sorted(results.unique_rows)
            
            for i, row_num in enumerate(row_numbers):
                log_file.write(f"{row_num:<6} | ")
                row_data = unique_rows[i]
                log_file.write(" | ".join(row_data) + "\n")
    
    def _save_results_to_csv(self, results: SearchResultCollection, criteria: SearchCriteria) -> None:
        """Save matching rows to a new CSV file"""
        unique_rows = results.get_unique_rows()
        
        if not unique_rows:
            print("❌ No unique rows to save")
            return
        
        # Generate filename
        base_name = FileNameGenerator.get_base_name(self.file_path)
        search_desc = criteria.search_value.replace(' ', '_')[:20]
        output_filename = f"{base_name}_search_{search_desc}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        try:
            print(f"💾 Saving {len(unique_rows)} matching rows to CSV...")
            
            with ProgressBar.create_progress_bar(unique_rows, "Writing search results", "rows"):
                FileHandler.write_csv_file(output_filename, self.headers, unique_rows)
            
            print(f"\n✅ Search results saved to CSV file!")
            print(f"   File: {output_filename}")
            print(f"   Rows saved: {StatisticsCalculator.format_number(len(unique_rows))}")
            print(f"   Original matches: {StatisticsCalculator.format_number(results.total_matches)}")
            
        except Exception as e:
            print(f"❌ Error saving CSV file: {e}")
    
    def _prompt_for_log_deletion(self, log_path: str) -> None:
        """Prompt user for log file deletion with Enter defaulting to yes"""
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