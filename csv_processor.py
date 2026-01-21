import csv
import os
import time
import glob
from datetime import datetime

# Try to import tqdm, use fallback if not available
try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False
    def tqdm(iterable, desc=None, unit=None):
        """Fallback tqdm function when library is not available."""
        if desc:
            print(f"{desc}...")
        return iterable

def get_csv_file_path():
    """Find CSV files in current directory or prompt for file path."""
    # Look for CSV files in current directory
    csv_files = glob.glob("*.csv")
    
    if not csv_files:
        # No CSV files found, ask for manual path input
        print("No CSV files found in current directory.")
        while True:
            file_path = input("Enter the path to your CSV file (or 'back' to return): ").strip()
            if file_path.lower() == 'back':
                return None
            if os.path.exists(file_path):
                return file_path
            else:
                print("File not found. Please enter a valid file path or 'back'.")
    
    elif len(csv_files) == 1:
        # Only one CSV file found, use it automatically
        selected_file = csv_files[0]
        print(f"Found CSV file: {selected_file}")
        while True:
            confirm = input("Use this file? (y/n/back): ").strip().lower()
            if confirm in ['y', 'yes', '']:
                return selected_file
            elif confirm == 'back':
                return None
            elif confirm in ['n', 'no']:
                # User declined, ask for manual path
                while True:
                    file_path = input("Enter the path to your CSV file (or 'back' to return): ").strip()
                    if file_path.lower() == 'back':
                        return None
                    if os.path.exists(file_path):
                        return file_path
                    else:
                        print("File not found. Please enter a valid file path or 'back'.")
            else:
                print("Please enter 'y' for yes, 'n' for no, or 'back' to return.")
    
    else:
        # Multiple CSV files found, let user choose
        print("Multiple CSV files found:")
        for i, file in enumerate(csv_files, 1):
            print(f"{i}. {file}")
        
        while True:
            choice = input("\nEnter file number, filename, or 'back' to return to menu: ").strip().lower()
            
            if choice == 'back':
                return None
            
            # Check if input is a number
            try:
                file_num = int(choice)
                if 1 <= file_num <= len(csv_files):
                    return csv_files[file_num - 1]
                else:
                    print(f"Invalid number. Please enter a number between 1 and {len(csv_files)}.")
            except ValueError:
                # Input is not a number, treat as filename
                if choice in [f.lower() for f in csv_files]:
                    # Find the actual filename (case-insensitive match)
                    for file in csv_files:
                        if file.lower() == choice:
                            return file
                elif choice.endswith('.csv') and os.path.exists(choice):
                    return choice
                else:
                    print("File not found. Please enter a valid file number, filename, or 'back'.")

def show_total_records(file_path):
    """Show total number of records excluding the header row."""
    try:
        print("Counting records...")
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header row
            
            # First pass to get total lines for progress bar
            rows = list(reader)
            total_records = 0
            
            # Process with progress bar
            for _ in tqdm(rows, desc="Processing records", unit="rows"):
                total_records += 1
                
            print(f"Total records (excluding header): {total_records}")
    except Exception as e:
        print(f"Error reading file: {e}")

def show_headers(file_path):
    """Print all headers separated by |."""
    try:
        print("Reading headers...")
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            
            # Add a small delay and progress indicator for header reading
            with tqdm(total=1, desc="Loading headers", unit="operation") as pbar:
                headers = next(reader)
                time.sleep(0.1)  # Small delay to show progress
                pbar.update(1)
                
            print("Headers: " + " | ".join(headers))
    except Exception as e:
        print(f"Error reading file: {e}")

def filter_data(file_path):
    """Filter data by column and value, save to new CSV file. Includes count functionality and null/empty search."""
    try:
        print("Loading data for filtering...")
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            headers = next(reader)
            
            # Load all rows for processing
            all_rows = list(reader)
            total_records = len(all_rows)
            
            # Display available columns
            print("Available columns:")
            for i, header in enumerate(headers, 1):
                print(f"{i}. {header}")
            
            # Get column selection from user
            print("\nYou can enter either:")
            print("- Column number (1, 2, 3, etc.)")
            print("- Column name (exact match)")
            print("- 'back' to return to main menu")
            
            column_input = input("Enter column number, name, or 'back': ").strip()
            
            if column_input.lower() == 'back':
                return
            
            # Check if input is a number
            try:
                column_num = int(column_input)
                if 1 <= column_num <= len(headers):
                    column_index = column_num - 1
                    column_name = headers[column_index]
                else:
                    print(f"Invalid column number. Please enter a number between 1 and {len(headers)}.")
                    return
            except ValueError:
                # Input is not a number, treat as column name
                column_name = column_input
                if column_name not in headers:
                    print("Column not found.")
                    return
                column_index = headers.index(column_name)
            
            # Get filter value
            print(f"\nFilter options for column '{column_name}':")
            print("- Enter a specific value to filter by")
            print("- Leave empty and press Enter to search for null/empty values")
            print("- Enter 'back' to return to main menu")
            
            filter_value = input(f"Enter the value to filter by in '{column_name}': ").strip()
            
            if filter_value.lower() == 'back':
                return
            
            # Determine if searching for empty/null values
            search_empty = (filter_value == "")
            
            if search_empty:
                print("Searching for null/empty values...")
                search_description = "empty/null values"
            else:
                print(f"Searching for exact match: '{filter_value}'...")
                search_description = f"'{filter_value}'"
            
            
            
            # Count matches first
            print("Counting matching records...")
            match_count = 0
            empty_due_to_missing_col = 0
            empty_due_to_empty_cell = 0
            
            for row in tqdm(all_rows, desc="Counting matches", unit="rows"):
                if search_empty:
                    # Search for empty/null values
                    if len(row) <= column_index:
                        # Row doesn't have this column (out of bounds), count as empty
                        match_count += 1
                        empty_due_to_missing_col += 1
                    else:
                        cell_value = row[column_index].strip()
                        if cell_value == "" or cell_value.lower() in ['null', 'none', 'n/a', 'na']:
                            match_count += 1
                            empty_due_to_empty_cell += 1
                else:
                    # Search for exact match
                    if len(row) > column_index:
                        cell_value = row[column_index].strip()
                        if cell_value == filter_value:
                            match_count += 1
            
            
            # Display count results
            print(f"\nCount Results:")
            print(f"Total records: {total_records:,}")
            print(f"Records matching {search_description}: {match_count:,}")
            print(f"Percentage: {(match_count/total_records*100):.2f}%")
            
            if match_count == 0:
                print("No matching records found.")
                return
            
            # Ask if user wants to proceed with filtering
            proceed = input(f"\nProceed to filter and save {match_count:,} matching records? (y/n/back): ").strip().lower()
            
            if proceed == 'back':
                return
            elif proceed not in ['y', 'yes']:
                print("Filtering cancelled.")
                return
            
            # Filter data with progress bar
            filtered_rows = []
            
            print("Filtering data...")
            for row in tqdm(all_rows, desc="Filtering rows", unit="rows"):
                if search_empty:
                    # Filter for empty/null values
                    if len(row) <= column_index:
                        # Row doesn't have this column (out of bounds), include as empty
                        filtered_rows.append(row)
                    else:
                        cell_value = row[column_index].strip()
                        if cell_value == "" or cell_value.lower() in ['null', 'none', 'n/a', 'na']:
                            filtered_rows.append(row)
                else:
                    # Filter for exact match
                    if len(row) > column_index:
                        cell_value = row[column_index].strip()
                        if cell_value == filter_value:
                            filtered_rows.append(row)
            
            # Create output filename
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            if search_empty:
                output_filename = f"{base_name}_filtered_{column_name}_empty.csv"
            else:
                # Clean filter value for filename
                clean_filter = filter_value.replace("/", "_").replace("\\", "_").replace(":", "_").replace("*", "_").replace("?", "_").replace("\"", "_").replace("<", "_").replace(">", "_").replace("|", "_")[:50]
                output_filename = f"{base_name}_filtered_{column_name}_{clean_filter}.csv"
            
            # Write filtered data to new file with progress bar
            print("Saving filtered data...")
            with open(output_filename, 'w', newline='', encoding='utf-8') as output_file:
                writer = csv.writer(output_file)
                writer.writerow(headers)  # Write headers
                
                # Write rows with progress bar
                for row in tqdm(filtered_rows, desc="Writing filtered data", unit="rows"):
                    writer.writerow(row)
            
            print(f"\nFiltering complete!")
            print(f"Filtered data saved to: {output_filename}")
            print(f"Total filtered records: {len(filtered_rows):,}")
            print(f"Search criteria: {search_description} in column '{column_name}'")
            
    except Exception as e:
        print(f"Error processing file: {e}")

def show_last_10_rows(file_path):
    """Show last 10 rows with optional filtering."""
    try:
        print("Loading data...")
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            headers = next(reader)
            
            # Ask user if they want to filter
            print("\nDo you want to filter the data before showing last 10 rows?")
            filter_choice = input("Enter 'y' for yes, 'n' for no, or 'back' to return: ").strip().lower()
            
            if filter_choice == 'back':
                return
            
            all_rows = list(reader)
            
            if filter_choice in ['y', 'yes']:
                # Show filter options
                print("Available columns:")
                for i, header in enumerate(headers, 1):
                    print(f"{i}. {header}")
                
                print("\nYou can enter either:")
                print("- Column number (1, 2, 3, etc.)")
                print("- Column name (exact match)")
                print("- 'back' to return to main menu")
                
                column_input = input("Enter column number, name, or 'back': ").strip()
                
                if column_input.lower() == 'back':
                    return
                
                # Parse column selection
                try:
                    column_num = int(column_input)
                    if 1 <= column_num <= len(headers):
                        column_index = column_num - 1
                        column_name = headers[column_index]
                    else:
                        print(f"Invalid column number. Please enter a number between 1 and {len(headers)}.")
                        return
                except ValueError:
                    column_name = column_input
                    if column_name not in headers:
                        print("Column not found.")
                        return
                    column_index = headers.index(column_name)
                
                # Get filter value
                filter_value = input(f"Enter the value to filter by in '{column_name}' (or 'back' to return): ").strip()
                
                if filter_value.lower() == 'back':
                    return
                
                # Filter data
                print("Filtering data...")
                filtered_rows = []
                for row in tqdm(all_rows, desc="Filtering rows", unit="rows"):
                    if len(row) > column_index and row[column_index] == filter_value:
                        filtered_rows.append(row)
                
                if not filtered_rows:
                    print("No matching records found.")
                    return
                
                # Get last 10 rows from filtered data with their original row numbers
                rows_to_show = filtered_rows[-10:] if len(filtered_rows) > 10 else filtered_rows
                # Calculate original row numbers for filtered data
                rows_with_numbers = []
                original_row_num = len(all_rows) + 2  # Start from end, +2 for header and 1-based indexing
                for i, row in enumerate(reversed(filtered_rows)):
                    if i < 10:  # Only for last 10 rows
                        # Find this row's position in original data
                        for j, orig_row in enumerate(reversed(all_rows)):
                            if orig_row == row:
                                excel_row_num = len(all_rows) - j + 1  # +1 for header row
                                rows_with_numbers.insert(0, (excel_row_num, row))
                                break
                    else:
                        break
                print(f"\nShowing last {len(rows_to_show)} rows from {len(filtered_rows)} filtered records:")
                
            else:
                # Show last 10 rows without filtering with their row numbers
                rows_to_show = all_rows[-10:] if len(all_rows) > 10 else all_rows
                # Calculate row numbers (Excel style: header is row 1, data starts at row 2)
                start_row_num = len(all_rows) - len(rows_to_show) + 2  # +2 for header and 1-based indexing
                rows_with_numbers = [(start_row_num + i, row) for i, row in enumerate(rows_to_show)]
                print(f"\nShowing last {len(rows_to_show)} rows from {len(all_rows)} total records:")
            
            # Display the data
            if not rows_to_show:
                print("No data to display.")
                return
            
            # Check if we have more than 5 columns
            if len(headers) > 5:
                # Save to log file for better readability
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                base_filename = os.path.splitext(os.path.basename(file_path))[0]
                log_filename = f"last_10_rows_{base_filename}_{timestamp}.log"
                log_path = os.path.join(os.path.dirname(os.path.abspath(file_path)), log_filename)
                
                # Write to log file
                with open(log_filename, 'w', encoding='utf-8') as log_file:
                    log_file.write(f"Last 10 Rows Report\n")
                    log_file.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    log_file.write(f"Source File: {file_path}\n")
                    
                    if filter_choice in ['y', 'yes']:
                        log_file.write(f"Filter Applied: {column_name} = '{filter_value}'\n")
                        log_file.write(f"Showing last {len(rows_to_show)} rows from {len(filtered_rows)} filtered records\n")
                    else:
                        log_file.write(f"No filter applied\n")
                        log_file.write(f"Showing last {len(rows_to_show)} rows from {len(all_rows)} total records\n")
                    
                    log_file.write("=" * 120 + "\n\n")
                    
                    # Calculate column widths for tabular format (no truncation)
                    # Add "Excel Row" column width calculation
                    row_num_width = max(len("Excel Row"), len(str(max(row_num for row_num, _ in rows_with_numbers))))
                    
                    col_widths = [row_num_width]  # Start with row number column
                    for i, header in enumerate(headers):
                        max_width = len(header)
                        for _, row in rows_with_numbers:
                            if i < len(row):
                                cell_width = len(str(row[i]))
                                max_width = max(max_width, cell_width)
                        # Set minimum width but allow full content display
                        col_widths.append(max(10, max_width))
                    
                    # Calculate total table width (including row number column)
                    total_width = sum(col_widths) + len(col_widths) * 3 + 1
                    
                    # Write table header
                    log_file.write("=" * total_width + "\n")
                    
                    # Write column headers (including Excel Row column)
                    header_parts = [f"{'Excel Row':<{col_widths[0]}}"]
                    for i, header in enumerate(headers):
                        header_parts.append(f"{header:<{col_widths[i+1]}}")
                    log_file.write("| " + " | ".join(header_parts) + " |\n")
                    
                    # Write separator
                    sep_parts = []
                    for width in col_widths:
                        sep_parts.append("-" * width)
                    log_file.write("|-" + "-|-".join(sep_parts) + "-|\n")
                    
                    # Write data rows (no truncation)
                    for row_num, row in rows_with_numbers:
                        data_parts = [f"{row_num:<{col_widths[0]}}"]
                        for i, header in enumerate(headers):
                            if i < len(row):
                                cell_value = str(row[i])
                            else:
                                cell_value = ""
                            # No truncation - show complete content
                            data_parts.append(f"{cell_value:<{col_widths[i+1]}}")
                        log_file.write("| " + " | ".join(data_parts) + " |\n")
                    
                    log_file.write("=" * total_width + "\n")
                
                # Show summary in console
                print(f"\nData has {len(headers)} columns (>5). Saved to log file for better readability.")
                print(f"Log file created: {log_filename}")
                print(f"Full path: {os.path.abspath(log_filename)}")
                print(f"Records saved: {len(rows_to_show)}")
                
                # Show first few columns in console for quick preview
                print(f"\nQuick preview (first 5 columns + Excel Row):")
                preview_headers = headers[:5]
                
                # Calculate column widths for preview (including Excel Row column)
                row_num_width = max(len("Excel Row"), len(str(max(row_num for row_num, _ in rows_with_numbers))))
                col_widths = [max(8, min(12, row_num_width))]  # Excel Row column
                
                for i in range(5):
                    if i < len(headers):
                        max_width = len(headers[i])
                        for _, row in rows_with_numbers:
                            if i < len(row):
                                cell_width = len(str(row[i]))
                                max_width = max(max_width, cell_width)
                        col_widths.append(max(8, min(20, max_width)))
                
                total_width = sum(col_widths) + (len(col_widths) - 1) * 3 + 4
                
                print("=" * total_width)
                
                # Print preview headers (including Excel Row)
                header_parts = [f"{'Excel Row':<{col_widths[0]}}"]
                for i, header in enumerate(preview_headers):
                    header_parts.append(f"{header:<{col_widths[i+1]}}")
                print("| " + " | ".join(header_parts) + " |")
                
                # Print separator
                sep_parts = []
                for width in col_widths:
                    sep_parts.append("-" * width)
                print("|-" + "-|-".join(sep_parts) + "-|")
                
                # Print preview data rows
                for row_num, row in rows_with_numbers:
                    data_parts = [f"{row_num:<{col_widths[0]}}"]
                    for i in range(5):
                        if i < len(headers) and i < len(row):
                            cell_value = str(row[i])
                            if len(cell_value) > col_widths[i+1]:
                                cell_value = cell_value[:col_widths[i+1]-3] + "..."
                        else:
                            cell_value = ""
                        data_parts.append(f"{cell_value:<{col_widths[i+1]}}")
                    print("| " + " | ".join(data_parts) + " |")
                
                print("=" * total_width)
                print(f"... and {len(headers) - 5} more columns (see log file for complete data)")
                
            else:
                # Display in console for 5 or fewer columns (including Excel Row column)
                # Calculate optimal column widths
                row_num_width = max(len("Excel Row"), len(str(max(row_num for row_num, _ in rows_with_numbers))))
                col_widths = [max(8, min(12, row_num_width))]  # Excel Row column
                
                for i, header in enumerate(headers):
                    max_width = len(header)
                    for _, row in rows_with_numbers:
                        if i < len(row):
                            cell_width = len(str(row[i]))
                            max_width = max(max_width, cell_width)
                    col_widths.append(max(8, min(30, max_width)))
                
                total_width = sum(col_widths) + (len(col_widths) - 1) * 3 + 4
                
                print("\n" + "=" * total_width)
                
                # Print headers (including Excel Row)
                header_parts = [f"{'Excel Row':<{col_widths[0]}}"]
                for i, header in enumerate(headers):
                    header_parts.append(f"{header:<{col_widths[i+1]}}")
                print("| " + " | ".join(header_parts) + " |")
                
                # Print separator
                sep_parts = []
                for width in col_widths:
                    sep_parts.append("-" * width)
                print("|-" + "-|-".join(sep_parts) + "-|")
                
                # Print data rows
                for row_num, row in rows_with_numbers:
                    data_parts = [f"{row_num:<{col_widths[0]}}"]
                    for i, header in enumerate(headers):
                        if i < len(row):
                            cell_value = str(row[i])
                            if len(cell_value) > col_widths[i+1]:
                                cell_value = cell_value[:col_widths[i+1]-3] + "..."
                        else:
                            cell_value = ""
                        data_parts.append(f"{cell_value:<{col_widths[i+1]}}")
                    print("| " + " | ".join(data_parts) + " |")
                
                print("=" * total_width)
            
    except Exception as e:
        print(f"Error processing file: {e}")

def check_duplicates(file_path):
    """Check for duplicate records and separate them from unique records."""
    try:
        print("Loading data to check for duplicates...")
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            headers = next(reader)
            
            # Load all rows for processing
            all_rows = list(reader)
            
            # Ask user which columns to use for duplicate checking
            print("\nSelect columns to check for duplicates:")
            print("Available columns:")
            for i, header in enumerate(headers, 1):
                print(f"{i}. {header}")
            
            print("\nOptions:")
            print("- Enter column numbers separated by commas (e.g., 1,2,3)")
            print("- Enter 'all' to check all columns")
            print("- Enter 'back' to return to main menu")
            
            column_input = input("Enter your choice: ").strip()
            
            if column_input.lower() == 'back':
                return
            
            if column_input.lower() == 'all':
                columns_to_check = list(range(len(headers)))
            else:
                try:
                    column_nums = [int(x.strip()) for x in column_input.split(',')]
                    columns_to_check = []
                    for num in column_nums:
                        if 1 <= num <= len(headers):
                            columns_to_check.append(num - 1)
                        else:
                            print(f"Invalid column number: {num}")
                            return
                except ValueError:
                    print("Invalid input. Please enter numbers separated by commas.")
                    return
            
            if not columns_to_check:
                print("No valid columns selected.")
                return
            
            # Normalize values: trim whitespace and convert to lowercase
            def normalize_value(value):
                return str(value).strip().lower()
            
            # Improved duplicate detection logic
            print("Checking for duplicates...")
            seen_records = {}
            unique_rows = []
            duplicate_rows = []
            duplicate_keys = set()
            
            # First pass: identify which keys have duplicates
            for row in all_rows:
                key_values = []
                for col_index in columns_to_check:
                    if col_index < len(row):
                        # Apply normalization to match Excel behavior
                        normalized_value = normalize_value(row[col_index])
                        key_values.append(normalized_value)
                    else:
                        key_values.append("")
                
                key = tuple(key_values)
                
                if key in seen_records:
                    duplicate_keys.add(key)
                else:
                    seen_records[key] = []
                seen_records[key].append(row)
            
            # Second pass: separate unique and duplicate records
            # New logic: first occurrence is unique, rest are duplicates
            for key, rows in seen_records.items():
                if key in duplicate_keys:
                    # First occurrence goes to unique, rest go to duplicates
                    unique_rows.append(rows[0])
                    duplicate_rows.extend(rows[1:])
                else:
                    
                    # No duplicates, add to unique
                    unique_rows.extend(rows)
            
            print(f"\nDuplicate check complete!")
            print(f"Total records: {len(all_rows)}")
            print(f"Unique records: {len(unique_rows)}")
            print(f"Duplicate records: {len(duplicate_rows)}")
            
            # Show which columns were used for duplicate checking
            column_names = [headers[i] for i in columns_to_check]
            print(f"Duplicate check based on columns: {', '.join(column_names)}")
            print(f"Normalization: Case insensitive with whitespace trimming")


            if len(duplicate_rows) == 0:
                print("✓ No duplicate records found.")
                return
            
            # Debug option to show sample duplicates
            debug_choice = input("Show sample duplicate groups for verification? (y/n): ").strip().lower()
            if debug_choice in ['y', 'yes']:
                print("\nSample duplicate groups (first 3 groups):")
                group_count = 0
                for key, rows in seen_records.items():
                    if key in duplicate_keys and group_count < 3:
                        print(f"\nGroup {group_count + 1} - Key: {key}")
                        for i, row in enumerate(rows[:3]):  # Show first 3 rows per group
                            display_values = []
                            for col_idx in columns_to_check:
                                if col_idx < len(row):
                                    display_values.append(f"'{row[col_idx]}'")
                                else:
                                    display_values.append("''")
                            print(f"  Row {i+1}: {' | '.join(display_values)}")
                        if len(rows) > 3:
                            print(f"  ... and {len(rows) - 3} more rows")
                        group_count += 1
                print()
            
            # Show duplicate count and ask for confirmation
            duplicate_groups = len(duplicate_keys)
            print(f"\n⚠️  Found {duplicate_groups} groups of duplicate records with {len(duplicate_rows)} total duplicate entries.")
            print(f"Note: First occurrence of each duplicate group is kept as unique, others are marked as duplicates.")
            
            while True:
                separate_choice = input("Do you want to separate duplicates into separate files? (y/n/back): ").strip().lower()
                
                if separate_choice == 'back':
                    return
                elif separate_choice in ['y', 'yes']:
                    # Create output filenames
                    base_name = os.path.splitext(os.path.basename(file_path))[0]
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    
                    unique_filename = f"{base_name}_unique_{timestamp}.csv"
                    duplicates_filename = f"{base_name}_duplicates_{timestamp}.csv"
                    
                    # Write unique records to file
                    print("Saving unique records...")
                    with open(unique_filename, 'w', newline='', encoding='utf-8') as output_file:
                        writer = csv.writer(output_file)
                        writer.writerow(headers)
                        
                        for row in tqdm(unique_rows, desc="Writing unique records", unit="rows"):
                            writer.writerow(row)
                    
                    # Write duplicate records to file
                    print("Saving duplicate records...")
                    with open(duplicates_filename, 'w', newline='', encoding='utf-8') as output_file:
                        writer = csv.writer(output_file)
                        writer.writerow(headers)
                        
                        for row in tqdm(duplicate_rows, desc="Writing duplicate records", unit="rows"):
                            writer.writerow(row)
                    
                    print(f"\n✓ Files created successfully:")
                    print(f"  Unique records: {unique_filename} ({len(unique_rows)} records)")
                    print(f"  Duplicate records: {duplicates_filename} ({len(duplicate_rows)} records)")
                    break
                    
                elif separate_choice in ['n', 'no']:
                    print("Duplicate separation cancelled.")
                    break
                else:
                    print("Please enter 'y' for yes, 'n' for no, or 'back' to return.")
            
    except Exception as e:
        print(f"Error checking duplicates: {e}")

def split_large_file(file_path):
    """Split large CSV file into smaller chunks and save in a new folder."""
    try:
        print("Analyzing file for splitting...")
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            headers = next(reader)
            
            # Count total rows first
            all_rows = list(reader)
            total_rows = len(all_rows)
            
            print(f"Total records (excluding header): {total_rows:,}")
            
            if total_rows <= 100000:  # 1 lakh
                print("File has less than 1 lakh records. Splitting may not be necessary.")
                continue_choice = input("Do you still want to split? (y/n): ").strip().lower()
                if continue_choice not in ['y', 'yes']:
                    return
            
            # Ask for chunk size
            print("\nSplit options:")
            print("1. 50,000 records per file")
            print("2. 100,000 records per file (1 lakh)")
            print("3. 500,000 records per file (5 lakh)")
            print("4. Custom size")
            print("5. Back to main menu")
            
            while True:
                choice = input("Enter your choice (1-5): ").strip()
                
                if choice == '1':
                    chunk_size = 50000
                    break
                elif choice == '2':
                    chunk_size = 100000
                    break
                elif choice == '3':
                    chunk_size = 500000
                    break
                elif choice == '4':
                    while True:
                        try:
                            chunk_size = int(input("Enter custom chunk size (number of records): ").strip())
                            if chunk_size > 0:
                                break
                            else:
                                print("Please enter a positive number.")
                        except ValueError:
                            print("Invalid input. Please enter a number.")
                    break
                elif choice == '5':
                    return
                else:
                    print("Invalid choice. Please enter 1, 2, 3, 4, or 5.")
            
            # Calculate number of files needed
            num_files = (total_rows + chunk_size - 1) // chunk_size  # Ceiling division
            
            print(f"\nSplit plan:")
            print(f"Chunk size: {chunk_size:,} records per file")
            print(f"Number of files to create: {num_files}")
            
            confirm = input("Proceed with splitting? (y/n/back): ").strip().lower()
            if confirm == 'back':
                return
            elif confirm not in ['y', 'yes']:
                print("File splitting cancelled.")
                return
            
            # Create output folder
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_folder = f"{base_name}_split_{timestamp}"
            
            # Create the folder if it doesn't exist
            os.makedirs(output_folder, exist_ok=True)
            print(f"Created folder: {output_folder}")
            
            # Split the file
            print("Splitting file...")
            files_created = []
            
            for file_num in range(num_files):
                start_idx = file_num * chunk_size
                end_idx = min(start_idx + chunk_size, total_rows)
                
                # Create filename with proper numbering
                output_filename = f"{base_name}_part_{file_num+1:03d}_of_{num_files:03d}.csv"
                output_path = os.path.join(output_folder, output_filename)
                
                # Write chunk to file
                with open(output_path, 'w', newline='', encoding='utf-8') as output_file:
                    writer = csv.writer(output_file)
                    writer.writerow(headers)  # Write headers to each file
                    
                    chunk_rows = all_rows[start_idx:end_idx]
                    for row in tqdm(chunk_rows, desc=f"Writing part {file_num+1}/{num_files}", unit="rows"):
                        writer.writerow(row)
                
                actual_records = end_idx - start_idx
                files_created.append((output_filename, actual_records))
                
            print(f"\n✓ File splitting complete!")
            print(f"Output folder: {output_folder}")
            print(f"Files created: {len(files_created)}")
            print("\nFile details:")
            
            total_written = 0
            for filename, record_count in files_created:
                print(f"  {filename}: {record_count:,} records")
                total_written += record_count
            
            print(f"\nSummary:")
            print(f"Original file: {total_rows:,} records")
            print(f"Total written: {total_written:,} records")
            print(f"Folder location: {os.path.abspath(output_folder)}")
            
    except Exception as e:
        print(f"Error splitting file: {e}")

def manage_log_files():
    """Manage and remove log files."""
    try:
        # Find all log files in current directory
        log_files = glob.glob("last_10_rows_*.log")
        
        if not log_files:
            print("No log files found in current directory.")
            return
        
        # Sort by modification time (newest first)
        log_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        
        print(f"\nFound {len(log_files)} log file(s):")
        print("="*80)
        
        # Display log files with details
        for i, log_file in enumerate(log_files, 1):
            file_size = os.path.getsize(log_file)
            mod_time = datetime.fromtimestamp(os.path.getmtime(log_file))
            print(f"{i}. {log_file}")
            print(f"   Size: {file_size} bytes | Modified: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("="*80)
        
        while True:
            print("\nLog File Management Options:")
            print("1. Delete specific log file")
            print("2. Delete all log files")
            print("3. Delete old log files (keep latest 5)")
            print("4. View log file content")
            print("5. Back to main menu")
            
            choice = input("Enter your choice (1-5): ").strip()
            
            if choice == '1':
                # Delete specific file
                try:
                    file_num = int(input(f"Enter file number to delete (1-{len(log_files)}): "))
                    if 1 <= file_num <= len(log_files):
                        file_to_delete = log_files[file_num - 1]
                        confirm = input(f"Delete '{file_to_delete}'? (y/n): ").strip().lower()
                        if confirm in ['y', 'yes']:
                            os.remove(file_to_delete)
                            print(f"✓ Deleted: {file_to_delete}")
                            log_files.remove(file_to_delete)  # Update list
                        else:
                            print("Deletion cancelled.")
                    else:
                        print("Invalid file number.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                except OSError as e:
                    print(f"Error deleting file: {e}")
            
            elif choice == '2':
                # Delete all files
                confirm = input(f"Delete ALL {len(log_files)} log files? (y/n): ").strip().lower()
                if confirm in ['y', 'yes']:
                    deleted_count = 0
                    for log_file in log_files[:]:  # Copy list to avoid modification during iteration
                        try:
                            os.remove(log_file)
                            print(f"✓ Deleted: {log_file}")
                            deleted_count += 1
                        except OSError as e:
                            print(f"✗ Error deleting {log_file}: {e}")
                    
                    print(f"Deleted {deleted_count} out of {len(log_files)} log files.")
                    log_files = []  # Clear the list
                else:
                    print("Deletion cancelled.")
            
            elif choice == '3':
                # Delete old files (keep latest 5)
                if len(log_files) <= 5:
                    print("5 or fewer log files exist. No files to delete.")
                else:
                    files_to_delete = log_files[5:]  # Keep first 5 (newest)
                    confirm = input(f"Delete {len(files_to_delete)} old log files (keeping latest 5)? (y/n): ").strip().lower()
                    if confirm in ['y', 'yes']:
                        deleted_count = 0
                        for log_file in files_to_delete:
                            try:
                                os.remove(log_file)
                                print(f"✓ Deleted: {log_file}")
                                deleted_count += 1
                            except OSError as e:
                                print(f"✗ Error deleting {log_file}: {e}")
                        
                        print(f"Deleted {deleted_count} old log files. Kept latest 5.")
                        log_files = log_files[:5]  # Update list
                    else:
                        print("Deletion cancelled.")
            
            elif choice == '4':
                # View log file content
                try:
                    file_num = int(input(f"Enter file number to view (1-{len(log_files)}): "))
                    if 1 <= file_num <= len(log_files):
                        file_to_view = log_files[file_num - 1]
                        print(f"\nContent of '{file_to_view}':")
                        print("="*80)
                        with open(file_to_view, 'r', encoding='utf-8') as f:
                            print(f.read())
                        print("="*80)
                    else:
                        print("Invalid file number.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                except OSError as e:
                    print(f"Error reading file: {e}")
            
            elif choice == '5':
                break
            else:
                print("Invalid choice. Please enter 1, 2, 3, 4, or 5.")
            
            # Refresh log files list if any changes were made
            if choice in ['1', '2', '3']:
                log_files = glob.glob("last_10_rows_*.log")
                log_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
                
                if not log_files:
                    print("\nNo log files remaining.")
                    break
    
    except Exception as e:
        print(f"Error managing log files: {e}")

def main():
    """Main function with menu system."""
    print("==================")
    print("CSV File Processor")
    print("==================")
    
    while True:
        file_path = get_csv_file_path()
        
        if file_path is None:
            print("\nSelect an option:")
            print("1. Try file selection again")
            print("2. Exit")
            
            choice = input("Enter your choice (1-2): ").strip()
            if choice == '1':
                continue
            elif choice == '2':
                print("Goodbye!")
                return
            else:
                print("Invalid choice. Please enter 1 or 2.")
                continue
        
        # Show confirmation of selected file
        print(f"\n✓ Selected file: {file_path}")
        print(f"File size: {os.path.getsize(file_path)} bytes")
        
        while True:
            print(f"\n{'='*50}")
            print(f"Working with: {os.path.basename(file_path)}")
            print(f"{'='*50}")
            print("\nSelect an option:")
            print("1. Show Total Records")
            print("2. Show Headers")
            print("3. Filter Data")
            print("4. Show Last 10 Rows")
            print("5. Check for Duplicates")
            print("6. Split Large File")
            print("7. Manage Log Files")
            print("8. Back to File Selection")
            print("9. Exit")
            
            choice = input("Enter your choice (1-9): ").strip()
            
            if choice == '1':
                show_total_records(file_path)
            elif choice == '2':
                show_headers(file_path)
            elif choice == '3':
                filter_data(file_path)
            elif choice == '4':
                show_last_10_rows(file_path)
            elif choice == '5':
                check_duplicates(file_path)
            elif choice == '6':
                split_large_file(file_path)
            elif choice == '7':
                manage_log_files()
            elif choice == '8':
                break  # Back to file selection
            elif choice == '9':
                print("Goodbye!")
                return
            else:
                print("Invalid choice. Please enter 1, 2, 3, 4, 5, 6, 7, 8, or 9.")

if __name__ == "__main__":
    main()