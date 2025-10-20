#!/usr/bin/env python3
"""
Dynamic CSV loader that automatically creates table schema based on CSV headers.
Works with any CSV file format without manual schema definition.
"""

import csv
import pymysql
import os
import sys
from decimal import Decimal

def infer_mysql_type(values):
    """
    Infer the MySQL column type from sample values.
    Tries to determine the most appropriate type based on data patterns.
    """
    # Filter out None/empty values
    non_empty = [v for v in values if v and str(v).strip()]
    
    if not non_empty:
        return "TEXT"
    
    # Try to detect if all values are integers
    try:
        all_ints = all(float(v).is_integer() for v in non_empty if v)
        if all_ints:
            max_val = max(int(float(v)) for v in non_empty)
            min_val = min(int(float(v)) for v in non_empty)
            
            # Choose appropriate INT type based on range
            if min_val >= 0:
                if max_val <= 255:
                    return "TINYINT UNSIGNED"
                elif max_val <= 65535:
                    return "SMALLINT UNSIGNED"
                elif max_val <= 16777215:
                    return "MEDIUMINT UNSIGNED"
                elif max_val <= 4294967295:
                    return "INT UNSIGNED"
                else:
                    return "BIGINT UNSIGNED"
            else:
                if -128 <= min_val and max_val <= 127:
                    return "TINYINT"
                elif -32768 <= min_val and max_val <= 32767:
                    return "SMALLINT"
                elif -8388608 <= min_val and max_val <= 8388607:
                    return "MEDIUMINT"
                elif -2147483648 <= min_val and max_val <= 2147483647:
                    return "INT"
                else:
                    return "BIGINT"
    except (ValueError, TypeError):
        pass
    
    # Try to detect if all values are floats/decimals
    try:
        all_floats = all(float(v) for v in non_empty)
        if all_floats:
            # Check if we need high precision
            max_decimals = max(len(str(v).split('.')[-1]) if '.' in str(v) else 0 for v in non_empty)
            if max_decimals > 2:
                return f"DECIMAL(20,{min(max_decimals, 10)})"
            return "DECIMAL(10,2)"
    except (ValueError, TypeError):
        pass
    
    # Check for boolean-like values
    unique_values = set(str(v).lower() for v in non_empty)
    if unique_values.issubset({'true', 'false', '1', '0', 'yes', 'no', 't', 'f', 'y', 'n'}):
        return "BOOLEAN"

    # Check for date patterns (stricter check)
    # Only consider it a date if it matches common date formats
    import re
    date_pattern = r'^\d{4}[-/]\d{1,2}[-/]\d{1,2}$|^\d{1,2}[-/]\d{1,2}[-/]\d{4}$'
    datetime_pattern = r'^\d{4}[-/]\d{1,2}[-/]\d{1,2}\s+\d{1,2}:\d{1,2}'

    if non_empty:
        sample_str = str(non_empty[0]).strip()
        if re.match(datetime_pattern, sample_str):
            return "DATETIME"
        elif re.match(date_pattern, sample_str):
            return "DATE"
    
    # Default to VARCHAR with appropriate length
    max_length = max(len(str(v)) for v in non_empty)
    if max_length <= 50:
        return "VARCHAR(100)"
    elif max_length <= 255:
        return "VARCHAR(255)"
    elif max_length <= 1000:
        return "VARCHAR(1000)"
    else:
        return "TEXT"

def sanitize_column_name(name):
    """
    Sanitize column names to be MySQL-compliant.
    Removes special characters and spaces, converts to lowercase.
    """
    # Replace spaces and special characters with underscores
    sanitized = ''.join(c if c.isalnum() else '_' for c in name)
    # Remove leading/trailing underscores and convert to lowercase
    sanitized = sanitized.strip('_').lower()
    # Ensure it doesn't start with a number
    if sanitized and sanitized[0].isdigit():
        sanitized = 'col_' + sanitized
    # MySQL reserved words handling
    if sanitized in ['index', 'key', 'order', 'group', 'where', 'select', 'from', 'table']:
        sanitized = sanitized + '_col'
    return sanitized if sanitized else 'column'

def analyze_csv(csv_path, sample_size=100):
    """
    Analyze CSV file to determine column types.
    Reads first N rows to infer types.
    """
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        original_headers = reader.fieldnames
        
        if not original_headers:
            raise ValueError("CSV file has no headers")
        
        # Create sanitized column name mapping
        column_mapping = {orig: sanitize_column_name(orig) for orig in original_headers}
        
        # Collect sample data for type inference
        sample_data = {col: [] for col in original_headers}
        
        for i, row in enumerate(reader):
            if i >= sample_size:
                break
            for col in original_headers:
                sample_data[col].append(row.get(col))
        
        # Infer types for each column
        schema = {}
        for orig_col, sanitized_col in column_mapping.items():
            mysql_type = infer_mysql_type(sample_data[orig_col])
            schema[sanitized_col] = {
                'original_name': orig_col,
                'type': mysql_type
            }
    
    return schema, column_mapping

def create_table(cursor, table_name, schema):
    """
    Create MySQL table with inferred schema.
    """
    # Drop table if exists
    cursor.execute(f"DROP TABLE IF EXISTS `{table_name}`")
    
    # Build CREATE TABLE statement
    columns = []
    columns.append("id INT AUTO_INCREMENT PRIMARY KEY")
    
    for col_name, col_info in schema.items():
        columns.append(f"`{col_name}` {col_info['type']}")
    
    columns.append("created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    
    create_stmt = f"""
    CREATE TABLE `{table_name}` (
        {', '.join(columns)}
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """
    
    cursor.execute(create_stmt)
    print(f"✓ Created table '{table_name}' with {len(schema)} columns")

def load_csv_data(cursor, table_name, csv_path, column_mapping):
    """
    Load CSV data into MySQL table.
    """
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        # Build column list for INSERT
        sanitized_cols = [column_mapping[col] for col in reader.fieldnames]
        placeholders = ', '.join(['%s'] * len(sanitized_cols))
        col_names = ', '.join([f"`{col}`" for col in sanitized_cols])
        
        insert_stmt = f"INSERT INTO `{table_name}` ({col_names}) VALUES ({placeholders})"
        
        # Batch insert for performance
        batch = []
        batch_size = 1000
        total_rows = 0
        
        for row in reader:
            values = [row.get(orig_col) if row.get(orig_col) else None 
                     for orig_col in reader.fieldnames]
            batch.append(values)
            
            if len(batch) >= batch_size:
                cursor.executemany(insert_stmt, batch)
                total_rows += len(batch)
                batch = []
                print(f"  Inserted {total_rows} rows...", end='\r')
        
        # Insert remaining rows
        if batch:
            cursor.executemany(insert_stmt, batch)
            total_rows += len(batch)
        
        print(f"\n✓ Loaded {total_rows} rows into '{table_name}'")

def main():
    # Database configuration from environment variables
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', 'rootpassword'),
        'charset': 'utf8mb4'
    }
    
    csv_path = os.getenv('CSV_PATH', '/docker-entrypoint-initdb.d/data.csv')
    table_name = os.getenv('TABLE_NAME', 'benchmark_data')
    database_name = os.getenv('DB_NAME', 'benchmark_db')
    
    if not os.path.exists(csv_path):
        print(f"✗ Error: CSV file not found at {csv_path}")
        sys.exit(1)
    
    print("="*60)
    print("Dynamic CSV Loader for MySQL")
    print("="*60)
    print(f"CSV File: {csv_path}")
    print(f"Database: {database_name}")
    print(f"Table: {table_name}")
    print("="*60)
    
    try:
        # Analyze CSV
        print("\n1. Analyzing CSV structure...")
        schema, column_mapping = analyze_csv(csv_path)
        
        print(f"\n   Detected columns:")
        for sanitized, info in schema.items():
            print(f"   - {info['original_name']:30} → {sanitized:30} ({info['type']})")
        
        # Connect to MySQL
        print(f"\n2. Connecting to MySQL...")
        conn = pymysql.connect(**db_config)
        cursor = conn.cursor()
        
        # Create database if not exists
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database_name}`")
        cursor.execute(f"USE `{database_name}`")
        print(f"✓ Using database '{database_name}'")
        
        # Create table
        print(f"\n3. Creating table...")
        create_table(cursor, table_name, schema)
        conn.commit()
        
        # Load data
        print(f"\n4. Loading data...")
        load_csv_data(cursor, table_name, csv_path, column_mapping)
        conn.commit()
        
        # Verify
        cursor.execute(f"SELECT COUNT(*) FROM `{table_name}`")
        count = cursor.fetchone()[0]
        print(f"\n5. Verification:")
        print(f"✓ Table '{table_name}' contains {count} rows")
        
        cursor.close()
        conn.close()
        
        print("\n" + "="*60)
        print("✓ CSV loading completed successfully!")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
