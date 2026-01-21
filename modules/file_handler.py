import csv
import os
import glob
from typing import List, Tuple, Optional, Generator



class FileHandler:
    @staticmethod
    def merge_files(file1_path: str, file2_path: str, output_path: str) -> None:
        """Merge two CSV files into a new file. Headers must match."""
        # Read headers
        headers1 = FileHandler.read_csv_headers(file1_path)
        headers2 = FileHandler.read_csv_headers(file2_path)
        
        if headers1 != headers2:
            raise ValueError(f"Headers do not match.\nFile 1: {headers1}\nFile 2: {headers2}")
            
        with open(output_path, 'w', newline='', encoding='utf-8') as out_file:
            writer = csv.writer(out_file)
            writer.writerow(headers1)
            
            # Write rows from first file
            for row in FileHandler.read_csv_rows(file1_path, skip_header=True):
                writer.writerow(row)
                
            # Write rows from second file
            for row in FileHandler.read_csv_rows(file2_path, skip_header=True):
                writer.writerow(row)

    @staticmethod
    def merge_multiple_files(file_paths: List[str], output_path: str) -> None:
        """Merge a list of CSV files into a new file. Headers must match."""
        if not file_paths:
            return

        # Read headers from the first file
        base_headers = FileHandler.read_csv_headers(file_paths[0])
        
        with open(output_path, 'w', newline='', encoding='utf-8') as out_file:
            writer = csv.writer(out_file)
            writer.writerow(base_headers)
            
            for file_path in file_paths:
                # verify headers
                current_headers = FileHandler.read_csv_headers(file_path)
                if current_headers != base_headers:
                     raise ValueError(f"Headers mismatch in file {os.path.basename(file_path)}.\nExpected: {base_headers}\nFound: {current_headers}")
                
                # Write rows
                for row in FileHandler.read_csv_rows(file_path, skip_header=True):
                    writer.writerow(row)

    @staticmethod
    def find_csv_files(directory: str = ".") -> List[str]:
        return glob.glob(os.path.join(directory, "*.csv"))
    
    @staticmethod
    def file_exists(file_path: str) -> bool:
        return os.path.exists(file_path)
    
    @staticmethod
    def get_file_size(file_path: str) -> int:
        return os.path.getsize(file_path)
    
    @staticmethod
    def read_csv_headers(file_path: str) -> List[str]:
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            return next(reader)
    
    @staticmethod
    def read_csv_rows(file_path: str, skip_header: bool = True) -> Generator[List[str], None, None]:
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            if skip_header:
                next(reader)
            for row in reader:
                yield row
    
    @staticmethod
    def read_all_csv_data(file_path: str) -> Tuple[List[str], List[List[str]]]:
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            headers = next(reader)
            rows = list(reader)
            return headers, rows
    
    @staticmethod
    def write_csv_file(file_path: str, headers: List[str], rows: List[List[str]]) -> None:
        with open(file_path, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(headers)
            writer.writerows(rows)
    
    @staticmethod
    def count_csv_records(file_path: str) -> int:
        count = 0
        for _ in FileHandler.read_csv_rows(file_path):
            count += 1
        return count


class FileNameGenerator:
    @staticmethod
    def get_base_name(file_path: str) -> str:
        return os.path.splitext(os.path.basename(file_path))[0]
    
    @staticmethod
    def clean_filename_part(text: str, max_length: int = 50) -> str:
        invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        clean_text = text
        for char in invalid_chars:
            clean_text = clean_text.replace(char, '_')
        return clean_text[:max_length]
    
    @staticmethod
    def generate_filtered_filename(base_name: str, column_name: str, filter_value: str, is_empty_filter: bool = False) -> str:
        if is_empty_filter:
            return f"{base_name}_filtered_{column_name}_empty.csv"
        else:
            clean_filter = FileNameGenerator.clean_filename_part(filter_value)
            return f"{base_name}_filtered_{column_name}_{clean_filter}.csv"
    
    @staticmethod
    def generate_timestamped_filename(base_name: str, suffix: str, extension: str = "csv") -> str:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{base_name}_{suffix}_{timestamp}.{extension}"


class DirectoryManager:
    @staticmethod
    def create_directory(dir_path: str) -> None:
        os.makedirs(dir_path, exist_ok=True)
    
    @staticmethod
    def find_files_by_pattern(pattern: str) -> List[str]:
        return glob.glob(pattern)
    
    @staticmethod
    def get_file_modification_time(file_path: str) -> float:
        return os.path.getmtime(file_path)
    
    @staticmethod
    def remove_file(file_path: str) -> None:
        os.remove(file_path)
    
    @staticmethod
    def get_absolute_path(file_path: str) -> str:
        return os.path.abspath(file_path)