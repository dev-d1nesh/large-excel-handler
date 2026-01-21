from typing import List, Tuple
from .file_handler import FileHandler, FileNameGenerator, DirectoryManager
from .csv_utils import ProgressBar, StatisticsCalculator
from .ui_handler import UserInputHandler, MenuUI


class SplitConfiguration:
    def __init__(self, chunk_size: int, total_rows: int):
        self.chunk_size = chunk_size
        self.total_rows = total_rows
        self.num_files = (total_rows + chunk_size - 1) // chunk_size
    
    def get_chunk_range(self, file_num: int) -> Tuple[int, int]:
        start_idx = file_num * self.chunk_size
        end_idx = min(start_idx + self.chunk_size, self.total_rows)
        return start_idx, end_idx
    
    def get_actual_records(self, file_num: int) -> int:
        start_idx, end_idx = self.get_chunk_range(file_num)
        return end_idx - start_idx


class FileSplitter:
    PRESET_SIZES = {
        '1': 50000,
        '2': 100000,
        '3': 500000
    }
    
    def __init__(self, file_path: str, headers: List[str] = None, rows: List[List[str]] = None):
        self.file_path = file_path
        
        # Use preloaded data if provided, otherwise load from file
        if headers is not None and rows is not None:
            self.headers = headers
            self.rows = rows
        else:
            # Fallback to loading from file (for backward compatibility)
            self.headers, self.rows = FileHandler.read_all_csv_data(file_path)
    
    def split_file_interactive(self) -> None:
        print("Analyzing file for splitting...")
        
        total_rows = len(self.rows)
        print(f"Total records (excluding header): {StatisticsCalculator.format_number(total_rows)}")
        
        if not self._should_proceed_with_small_file(total_rows):
            return
        
        chunk_size = self._get_chunk_size()
        if chunk_size is None:
            return
        
        config = SplitConfiguration(chunk_size, total_rows)
        
        if not self._confirm_split_plan(config):
            return
        
        self._execute_file_split(config)
    
    def _should_proceed_with_small_file(self, total_rows: int) -> bool:
        if total_rows <= 100000:
            print("File has less than 1 lakh records. Splitting may not be necessary.")
            return UserInputHandler.get_yes_no_input("Do you still want to split?")
        return True
    
    def _get_chunk_size(self) -> int:
        while True:
            choice = MenuUI.show_split_options_menu()
            
            if choice in self.PRESET_SIZES:
                return self.PRESET_SIZES[choice]
            elif choice == '4':
                return self._get_custom_chunk_size()
            elif choice == '5':
                return None
            else:
                print("Invalid choice. Please enter 1, 2, 3, 4, or 5.")
    
    def _get_custom_chunk_size(self) -> int:
        while True:
            try:
                chunk_size = int(input("Enter custom chunk size (number of records): ").strip())
                if chunk_size > 0:
                    return chunk_size
                else:
                    print("Please enter a positive number.")
            except ValueError:
                print("Invalid input. Please enter a number.")
    
    def _confirm_split_plan(self, config: SplitConfiguration) -> bool:
        print(f"\nSplit plan:")
        print(f"Chunk size: {StatisticsCalculator.format_number(config.chunk_size)} records per file")
        print(f"Number of files to create: {config.num_files}")
        
        confirm = UserInputHandler.get_user_choice(
            "Proceed with splitting? (y/n/back): ",
            ['y', 'yes', 'n', 'no', 'back']
        )
        
        if confirm == 'back':
            return False
        elif confirm not in ['y', 'yes']:
            print("File splitting cancelled.")
            return False
        
        return True
    
    def _execute_file_split(self, config: SplitConfiguration) -> None:
        output_folder = self._create_output_folder()
        print(f"Created folder: {output_folder}")
        
        files_created = self._split_files(config, output_folder)
        
        self._display_completion_summary(output_folder, files_created, config.total_rows)
    
    def _create_output_folder(self) -> str:
        base_name = FileNameGenerator.get_base_name(self.file_path)
        output_folder = FileNameGenerator.generate_timestamped_filename(base_name, "split", "")
        output_folder = output_folder.rstrip('.')
        
        DirectoryManager.create_directory(output_folder)
        return output_folder
    
    def _split_files(self, config: SplitConfiguration, output_folder: str) -> List[Tuple[str, int]]:
        print("Splitting file...")
        files_created = []
        
        for file_num in range(config.num_files):
            filename, record_count = self._create_split_file(config, output_folder, file_num)
            files_created.append((filename, record_count))
        
        return files_created
    
    def _create_split_file(self, config: SplitConfiguration, output_folder: str, file_num: int) -> Tuple[str, int]:
        start_idx, end_idx = config.get_chunk_range(file_num)
        
        output_filename = self._generate_split_filename(config, file_num)
        output_path = DirectoryManager.get_absolute_path(f"{output_folder}/{output_filename}")
        
        chunk_rows = self.rows[start_idx:end_idx]
        
        progress_desc = f"Writing part {file_num+1}/{config.num_files}"
        with ProgressBar.create_progress_bar(chunk_rows, progress_desc, "rows"):
            FileHandler.write_csv_file(output_path, self.headers, chunk_rows)
        
        actual_records = end_idx - start_idx
        return output_filename, actual_records
    
    def _generate_split_filename(self, config: SplitConfiguration, file_num: int) -> str:
        base_name = FileNameGenerator.get_base_name(self.file_path)
        return f"{base_name}_part_{file_num+1:03d}_of_{config.num_files:03d}.csv"
    
    def _display_completion_summary(self, output_folder: str, files_created: List[Tuple[str, int]], total_rows: int) -> None:
        print(f"\n✓ File splitting complete!")
        print(f"Output folder: {output_folder}")
        print(f"Files created: {len(files_created)}")
        print("\nFile details:")
        
        total_written = 0
        for filename, record_count in files_created:
            print(f"  {filename}: {StatisticsCalculator.format_number(record_count)} records")
            total_written += record_count
        
        print(f"\nSummary:")
        print(f"Original file: {StatisticsCalculator.format_number(total_rows)} records")
        print(f"Total written: {StatisticsCalculator.format_number(total_written)} records")
        print(f"Folder location: {DirectoryManager.get_absolute_path(output_folder)}")


class SplitValidator:
    @staticmethod
    def validate_split_size(chunk_size: int, total_rows: int) -> bool:
        if chunk_size >= total_rows:
            print(f"Warning: Chunk size ({chunk_size}) is larger than total rows ({total_rows}).")
            return UserInputHandler.get_yes_no_input("This will create only one file. Continue?")
        return True
    
    @staticmethod
    def validate_output_space(estimated_files: int) -> bool:
        if estimated_files > 100:
            print(f"Warning: This will create {estimated_files} files.")
            return UserInputHandler.get_yes_no_input("This is a large number of files. Continue?")
        return True
    
    @staticmethod
    def estimate_disk_space_needed(file_size: int, num_files: int) -> int:
        return file_size * num_files
    
    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"