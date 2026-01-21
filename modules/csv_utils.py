import time
from typing import List, Dict, Any, Optional

try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False
    def tqdm(iterable, desc=None, unit=None):
        if desc:
            print(f"{desc}...")
        return iterable


class ProgressBar:
    @staticmethod
    def create_progress_bar(iterable, description: str, unit: str = "items"):
        return tqdm(iterable, desc=description, unit=unit)
    
    @staticmethod
    def create_simple_progress_bar(total: int, description: str, unit: str = "operation"):
        if HAS_TQDM:
            return tqdm(total=total, desc=description, unit=unit)
        else:
            print(f"{description}...")
            return DummyProgressBar()


class DummyProgressBar:
    def update(self, n=1):
        pass
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        pass


class InteractiveLoader:
    """Interactive loader with time estimation and visual feedback"""
    
    @staticmethod
    def count_with_progress(file_path: str, description: str = "Counting records") -> int:
        """Count CSV records with interactive progress and time estimation"""
        import os
        import sys
        import threading
        from .file_handler import FileHandler
        
        # Get file size for estimation
        file_size = os.path.getsize(file_path)
        
        # Initialize counters
        count = 0
        start_time = time.time()
        
        # Create a flag to control the display thread
        stop_display = threading.Event()
        
        def display_progress():
            """Display animated progress with time estimation"""
            animation_chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
            animation_index = 0
            
            while not stop_display.is_set():
                elapsed_time = time.time() - start_time
                
                if count > 0 and elapsed_time > 1:
                    # Estimate based on records processed and file size
                    rate = count / elapsed_time
                    estimated_total_time = file_size / (elapsed_time * 1024)  # Rough estimation
                    remaining_time = max(0, estimated_total_time - elapsed_time)
                    
                    # Format time
                    if remaining_time > 60:
                        time_str = f"{remaining_time/60:.1f}m remaining"
                    elif remaining_time > 10:
                        time_str = f"{remaining_time:.0f}s remaining"
                    elif remaining_time > 1:
                        time_str = f"{remaining_time:.1f}s remaining"
                    else:
                        time_str = "almost done"
                    
                    progress_msg = f"\r{animation_chars[animation_index]} {description}... {count:,} records | {time_str}"
                else:
                    progress_msg = f"\r{animation_chars[animation_index]} {description}... {count:,} records | initializing"
                
                sys.stdout.write(progress_msg)
                sys.stdout.flush()
                
                animation_index = (animation_index + 1) % len(animation_chars)
                time.sleep(0.1)
        
        # Start display thread
        display_thread = threading.Thread(target=display_progress, daemon=True)
        display_thread.start()
        
        try:
            # Count records
            for _ in FileHandler.read_csv_rows(file_path):
                count += 1
                
                # Update display every 1000 records for better performance
                if count % 1000 == 0:
                    time.sleep(0.001)  # Small delay to allow display updates
            
        finally:
            # Stop display thread and show final result
            stop_display.set()
            display_thread.join(timeout=0.5)
            
            elapsed_time = time.time() - start_time
            sys.stdout.write(f"\r✓ {description} completed! {count:,} records found in {elapsed_time:.1f}s")
            sys.stdout.write(" " * 20)  # Clear any remaining characters
            sys.stdout.write("\n")
            sys.stdout.flush()
        
        return count
    
    @staticmethod
    def load_with_progress(operation_func, description: str = "Loading", estimated_time: float = None):
        """Generic loader for any operation with progress animation"""
        import sys
        import threading
        
        start_time = time.time()
        stop_display = threading.Event()
        result_container = [None]
        error_container = [None]
        
        def display_progress():
            """Display animated progress"""
            animation_chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
            animation_index = 0
            
            while not stop_display.is_set():
                elapsed_time = time.time() - start_time
                
                if estimated_time and elapsed_time < estimated_time:
                    remaining_time = estimated_time - elapsed_time
                    if remaining_time > 10:
                        time_str = f"~{remaining_time:.0f}s remaining"
                    else:
                        time_str = f"~{remaining_time:.1f}s remaining"
                    progress_msg = f"\r{animation_chars[animation_index]} {description}... | {time_str}"
                else:
                    progress_msg = f"\r{animation_chars[animation_index]} {description}... | {elapsed_time:.1f}s"
                
                sys.stdout.write(progress_msg)
                sys.stdout.flush()
                
                animation_index = (animation_index + 1) % len(animation_chars)
                time.sleep(0.1)
        
        def run_operation():
            """Run the actual operation"""
            try:
                result_container[0] = operation_func()
            except Exception as e:
                error_container[0] = e
            finally:
                stop_display.set()
        
        # Start both threads
        display_thread = threading.Thread(target=display_progress, daemon=True)
        operation_thread = threading.Thread(target=run_operation, daemon=True)
        
        display_thread.start()
        operation_thread.start()
        
        # Wait for operation to complete
        operation_thread.join()
        
        # Stop display and show result
        stop_display.set()
        display_thread.join(timeout=0.5)
        
        elapsed_time = time.time() - start_time
        
        if error_container[0]:
            sys.stdout.write(f"\r✗ {description} failed after {elapsed_time:.1f}s")
            sys.stdout.write(" " * 20)
            sys.stdout.write("\n")
            sys.stdout.flush()
            raise error_container[0]
        else:
            sys.stdout.write(f"\r✓ {description} completed in {elapsed_time:.1f}s")
            sys.stdout.write(" " * 20)
            sys.stdout.write("\n")
            sys.stdout.flush()
            return result_container[0]


class ColumnSelector:
    @staticmethod
    def parse_column_input(column_input: str, headers: List[str]) -> Optional[int]:
        try:
            column_num = int(column_input)
            if 1 <= column_num <= len(headers):
                return column_num - 1
            else:
                return None
        except ValueError:
            if column_input in headers:
                return headers.index(column_input)
            return None
    
    @staticmethod
    def get_column_name(column_index: int, headers: List[str]) -> str:
        return headers[column_index] if 0 <= column_index < len(headers) else ""


class DataNormalizer:
    @staticmethod
    def normalize_value(value: str) -> str:
        return str(value).strip().lower()
    
    @staticmethod
    def is_empty_value(value: str) -> bool:
        normalized = DataNormalizer.normalize_value(value)
        return normalized == "" or normalized in ['null', 'none', 'n/a', 'na']


class RowFormatter:
    @staticmethod
    def calculate_column_widths(headers: List[str], rows: List[List[str]], max_width: int = 30) -> List[int]:
        widths = []
        for i, header in enumerate(headers):
            max_col_width = len(header)
            for row in rows:
                if i < len(row):
                    cell_width = len(str(row[i]))
                    max_col_width = max(max_col_width, cell_width)
            widths.append(max(8, min(max_width, max_col_width)))
        return widths
    
    @staticmethod
    def format_table_row(row_data: List[str], widths: List[int], truncate: bool = True) -> str:
        formatted_parts = []
        for i, cell in enumerate(row_data):
            if i < len(widths):
                cell_str = str(cell)
                if truncate and len(cell_str) > widths[i]:
                    cell_str = cell_str[:widths[i]-3] + "..."
                formatted_parts.append(f"{cell_str:<{widths[i]}}")
        return "| " + " | ".join(formatted_parts) + " |"
    
    @staticmethod
    def create_table_separator(widths: List[int]) -> str:
        sep_parts = ["-" * width for width in widths]
        return "|-" + "-|-".join(sep_parts) + "-|"
    
    @staticmethod
    def create_table_border(widths: List[int]) -> str:
        total_width = sum(widths) + (len(widths) - 1) * 3 + 4
        return "=" * total_width


class StatisticsCalculator:
    @staticmethod
    def calculate_percentage(part: int, total: int) -> float:
        return (part / total * 100) if total > 0 else 0.0
    
    @staticmethod
    def format_number(number: int) -> str:
        return f"{number:,}"
    
    @staticmethod
    def format_percentage(percentage: float) -> str:
        return f"{percentage:.2f}%"


class CSVValidator:
    @staticmethod
    def validate_column_index(column_index: int, headers: List[str]) -> bool:
        return 0 <= column_index < len(headers)
    
    @staticmethod
    def validate_row_has_column(row: List[str], column_index: int) -> bool:
        return len(row) > column_index
    
    @staticmethod
    def get_cell_value(row: List[str], column_index: int, default: str = "") -> str:
        return row[column_index] if CSVValidator.validate_row_has_column(row, column_index) else default