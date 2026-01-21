# Large CSV Handler

A robust Python application for processing and analyzing large CSV files efficiently. This tool allows you to perform various operations on massive datasets without needing to load them entirely into Excel.

## Features

- **📊 Data Overview**: Instantly view total record counts and headers.
- **🔍 Search & Filter**: Search for specific data or filter records by column values.
- **✂️ File Splitting**: Split massive CSV files into smaller, manageable chunks (e.g., 50k, 100k records).
- **🧪 Duplicate Detection**: Identify and separate duplicate records based on specific columns.
- **🔗 File Merging**: **[NEW]** Merge two CSV files with identical headers into a single file.
- **👀 Data Inspection**: View the last 10 rows or inspect file statistics.
- **📝 Log Management**: built-in logging system for tracking operations.

## Usage

1. **Start the application:**
   ```bash
   python process_excel.py
   ```
   *By default, the application looks for CSV files in the current directory (`.`).*

   **To specify a different directory:**
   ```bash
   python process_excel.py --directory /path/to/my/csv/files
   ```

2. **Select a file:**
   The application will list all CSV files in the selected directory (default: current directory). Enter the number corresponding to the file you want to process.

3. **Choose an operation:**
   Use the interactive menu to select an operation:
   - `1-2`: View basic file info.
   - `3`: Filter data by column value.
   - `4`: View the end of the file.
   - `5`: Check for duplicates.
   - `6`: Split the file into smaller parts.
   - `7`: Search for text patterns.
   - `8`: Manage logs.
   - `11`: **Merge with another file**.

## Merging CSV Files

You can combine two CSV files that share the same structure:
1. Select the primary file from the main menu.
2. Choose option **11. Merge with another file**.
3. Select the second file from the list.
4. The application will verify that headers match and create a new timestamped file (e.g., `filename_merged_YYYYMMDD_HHMMSS.csv`) containing records from both files.