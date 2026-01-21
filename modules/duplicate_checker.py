from typing import List, Dict, Tuple, Set
from .file_handler import FileHandler, FileNameGenerator
from .csv_utils import ProgressBar, DataNormalizer, StatisticsCalculator
from .ui_handler import ColumnSelectionUI, UserInputHandler, DisplayFormatter


class DuplicateDetector:
    def __init__(self, columns_to_check: List[int]):
        self.columns_to_check = columns_to_check
        self.seen_records: Dict[tuple, List[List[str]]] = {}
        self.duplicate_keys: Set[tuple] = set()
    
    def find_duplicates(self, rows: List[List[str]]) -> Tuple[List[List[str]], List[List[str]]]:
        self._identify_duplicate_keys(rows)
        return self._separate_unique_and_duplicates()
    
    def _identify_duplicate_keys(self, rows: List[List[str]]) -> None:
        self.seen_records.clear()
        self.duplicate_keys.clear()
        
        # Use progress bar for duplicate identification
        for row in ProgressBar.create_progress_bar(rows, "Analyzing records for duplicates", "rows"):
            key = self._create_row_key(row)
            
            if key in self.seen_records:
                self.duplicate_keys.add(key)
            else:
                self.seen_records[key] = []
            
            self.seen_records[key].append(row)
    
    def _create_row_key(self, row: List[str]) -> tuple:
        key_values = []
        for col_index in self.columns_to_check:
            if col_index < len(row):
                normalized_value = DataNormalizer.normalize_value(row[col_index])
                key_values.append(normalized_value)
            else:
                key_values.append("")
        return tuple(key_values)
    
    def _separate_unique_and_duplicates(self) -> Tuple[List[List[str]], List[List[str]]]:
        unique_rows = []
        duplicate_rows = []
        
        # Use progress bar for separation process
        items_to_process = list(self.seen_records.items())
        for key, rows in ProgressBar.create_progress_bar(items_to_process, "Separating unique and duplicate records", "groups"):
            if key in self.duplicate_keys:
                unique_rows.append(rows[0])
                duplicate_rows.extend(rows[1:])
            else:
                unique_rows.extend(rows)
        
        return unique_rows, duplicate_rows
    
    def get_sample_duplicate_groups(self, max_groups: int = 3) -> List[Tuple[tuple, List[List[str]]]]:
        sample_groups = []
        group_count = 0
        
        for key, rows in self.seen_records.items():
            if key in self.duplicate_keys and group_count < max_groups:
                sample_groups.append((key, rows))
                group_count += 1
        
        return sample_groups


class DuplicateChecker:
    def __init__(self, file_path: str, headers: List[str] = None, rows: List[List[str]] = None):
        self.file_path = file_path
        
        # Use preloaded data if provided, otherwise load from file
        if headers is not None and rows is not None:
            self.headers = headers
            self.rows = rows
        else:
            # Fallback to loading from file (for backward compatibility)
            self.headers, self.rows = FileHandler.read_all_csv_data(file_path)
    
    def check_duplicates_interactive(self) -> None:
        
        columns_to_check = self._get_columns_for_duplicate_check()
        if columns_to_check is None:
            return
        
        detector = DuplicateDetector(columns_to_check)
        unique_rows, duplicate_rows = self._perform_duplicate_check(detector)
        
        self._display_results(unique_rows, duplicate_rows, columns_to_check, detector)
        
        if duplicate_rows:
            self._handle_duplicate_separation(unique_rows, duplicate_rows)
    
    def _get_columns_for_duplicate_check(self) -> List[int]:
        print("\nSelect columns to check for duplicates:")
        return ColumnSelectionUI.select_multiple_columns(self.headers)
    
    def _perform_duplicate_check(self, detector: DuplicateDetector) -> Tuple[List[List[str]], List[List[str]]]:
        print(f"Checking for duplicates in {len(self.rows):,} records...")
        return detector.find_duplicates(self.rows)
    
    def _display_results(self, unique_rows: List[List[str]], duplicate_rows: List[List[str]], 
                        columns_to_check: List[int], detector: DuplicateDetector) -> None:
        column_names = [self.headers[i] for i in columns_to_check]
        DisplayFormatter.display_duplicate_results(
            len(self.rows), len(unique_rows), len(duplicate_rows), column_names
        )
        
        if len(duplicate_rows) == 0:
            print("✓ No duplicate records found.")
            return
        
        if self._should_show_sample_duplicates():
            self._show_sample_duplicate_groups(detector, columns_to_check)
        
        self._show_duplicate_summary(detector)
    
    def _should_show_sample_duplicates(self) -> bool:
        return UserInputHandler.get_yes_no_input("Show sample duplicate groups for verification?")
    
    def _show_sample_duplicate_groups(self, detector: DuplicateDetector, columns_to_check: List[int]) -> None:
        print("\nSample duplicate groups (first 3 groups):")
        sample_groups = detector.get_sample_duplicate_groups()
        
        for group_num, (key, rows) in enumerate(sample_groups, 1):
            print(f"\nGroup {group_num} - Key: {key}")
            for i, row in enumerate(rows[:3]):
                display_values = []
                for col_idx in columns_to_check:
                    if col_idx < len(row):
                        display_values.append(f"'{row[col_idx]}'")
                    else:
                        display_values.append("''")
                print(f"  Row {i+1}: {' | '.join(display_values)}")
            if len(rows) > 3:
                print(f"  ... and {len(rows) - 3} more rows")
        print()
    
    def _show_duplicate_summary(self, detector: DuplicateDetector) -> None:
        duplicate_groups = len(detector.duplicate_keys)
        total_duplicates = sum(len(rows) - 1 for key, rows in detector.seen_records.items() 
                              if key in detector.duplicate_keys)
        
        print(f"\n⚠️  Found {duplicate_groups} groups of duplicate records with {total_duplicates} total duplicate entries.")
        print(f"Note: First occurrence of each duplicate group is kept as unique, others are marked as duplicates.")
    
    def _handle_duplicate_separation(self, unique_rows: List[List[str]], duplicate_rows: List[List[str]]) -> None:
        while True:
            separate_choice = UserInputHandler.get_user_choice(
                "Do you want to separate duplicates into separate files? (y/n/back): ",
                ['y', 'yes', 'n', 'no', 'back']
            )
            
            if separate_choice == 'back':
                return
            elif separate_choice in ['y', 'yes']:
                self._create_separated_files(unique_rows, duplicate_rows)
                break
            elif separate_choice in ['n', 'no']:
                print("Duplicate separation cancelled.")
                break
    
    def _create_separated_files(self, unique_rows: List[List[str]], duplicate_rows: List[List[str]]) -> None:
        base_name = FileNameGenerator.get_base_name(self.file_path)
        
        unique_filename = FileNameGenerator.generate_timestamped_filename(base_name, "unique")
        duplicates_filename = FileNameGenerator.generate_timestamped_filename(base_name, "duplicates")
        
        print("Saving unique records...")
        self._save_records_to_file(unique_filename, unique_rows, "Writing unique records")
        
        print("Saving duplicate records...")
        self._save_records_to_file(duplicates_filename, duplicate_rows, "Writing duplicate records")
        
        self._display_completion_message(unique_filename, unique_rows, duplicates_filename, duplicate_rows)
    
    def _save_records_to_file(self, filename: str, rows: List[List[str]], description: str) -> None:
        with ProgressBar.create_progress_bar(rows, description, "rows"):
            FileHandler.write_csv_file(filename, self.headers, rows)
    
    def _display_completion_message(self, unique_filename: str, unique_rows: List[List[str]], 
                                  duplicates_filename: str, duplicate_rows: List[List[str]]) -> None:
        print(f"\n✓ Files created successfully:")
        print(f"  Unique records: {unique_filename} ({StatisticsCalculator.format_number(len(unique_rows))} records)")
        print(f"  Duplicate records: {duplicates_filename} ({StatisticsCalculator.format_number(len(duplicate_rows))} records)")


class DuplicateAnalyzer:
    @staticmethod
    def analyze_duplicate_patterns(detector: DuplicateDetector, headers: List[str]) -> Dict[str, any]:
        analysis = {
            'total_groups': len(detector.duplicate_keys),
            'largest_group_size': 0,
            'average_group_size': 0,
            'column_analysis': {}
        }
        
        if detector.duplicate_keys:
            group_sizes = []
            for key in detector.duplicate_keys:
                group_size = len(detector.seen_records[key])
                group_sizes.append(group_size)
                analysis['largest_group_size'] = max(analysis['largest_group_size'], group_size)
            
            analysis['average_group_size'] = sum(group_sizes) / len(group_sizes)
        
        return analysis
    
    @staticmethod
    def suggest_deduplication_strategy(analysis: Dict[str, any]) -> str:
        if analysis['total_groups'] == 0:
            return "No duplicates found. No action needed."
        
        if analysis['largest_group_size'] > 10:
            return "Large duplicate groups detected. Consider manual review before automatic removal."
        
        if analysis['average_group_size'] > 3:
            return "Multiple duplicates per group. Review duplicate criteria and consider keeping only first occurrence."
        
        return "Standard deduplication recommended. Keep first occurrence of each duplicate group."