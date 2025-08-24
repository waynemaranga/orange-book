#!/usr/bin/env python3
"""
Convert JSON section files to SQLite database with proper schema handling.
"""

import json
import sqlite3
import os
from pathlib import Path
from collections import defaultdict, Counter
from typing import Any, LiteralString, Tuple


def get_column_types(data: dict[str, dict]) -> dict[str, str]:
    """Analyze data to determine appropriate SQL types for each column."""
    column_types = defaultdict(set)
    
    for item in data.values():
        for key, value in item.items():
            if value is None:
                continue
            elif isinstance(value, bool):
                column_types[key].add('BOOLEAN')
            elif isinstance(value, int):
                column_types[key].add('INTEGER')
            elif isinstance(value, float):
                column_types[key].add('REAL')
            elif isinstance(value, (dict, list)):
                column_types[key].add('TEXT')  # Store as JSON string
            else:
                column_types[key].add('TEXT')
    
    # Resolve conflicts - prioritize most general type
    type_priority: dict[str, int] = {'TEXT': 4, 'REAL': 3, 'INTEGER': 2, 'BOOLEAN': 1}
    resolved_types = {}
    
    for column, types in column_types.items():
        if len(types) > 1:
            print(f"Warning: Column '{column}' has mixed types: {types}")
            resolved_types[column] = max(types, key=lambda x: type_priority[x])
        else:
            resolved_types[column] = list(types)[0]
    
    return resolved_types


def handle_duplicate_columns(columns: list[str]) -> list[str]:
    """Handle duplicate column names by adding suffixes (case-insensitive)."""
    seen_lower = {}
    seen_actual = {}
    result = []
    
    for col in columns:
        col_lower: str = col.lower()
        if col_lower in seen_lower:
            seen_lower[col_lower] += 1
            new_name = f"{col}_{seen_lower[col_lower]}"
            result.append(new_name)
            print(f"Warning: Renamed duplicate column '{col}' to '{new_name}' (case-insensitive conflict)")
        else:
            seen_lower[col_lower] = 0
            seen_actual[col_lower] = col
            result.append(col)
    
    return result


def create_table_schema(table_name: str, columns: list[str], column_types: dict[str, str]) -> str:
    """Generate CREATE TABLE SQL statement."""
    # Add primary key for designation
    pk_column = "designation TEXT PRIMARY KEY"
    
    # Build other columns - use backticks to handle special column names
    other_columns = []
    for col in columns:
        if col != "designation":
            # Handle renamed columns (with _1, _2 suffixes) for type lookup
            if '_' in col and col.split('_')[-1].isdigit():
                original_col: str = '_'.join(col.split('_')[:-1])
            else:
                original_col = col
            sql_type: str = column_types.get(original_col, 'TEXT')
            # Use backticks to handle column names with special characters
            other_columns.append(f"`{col}` {sql_type}")
    
    all_columns: list[str] = [pk_column] + other_columns
    return f"CREATE TABLE `{table_name}` (\n    " + ",\n    ".join(all_columns) + "\n);"


def insert_data(cursor: sqlite3.Cursor, table_name: str, data: dict[str, dict], columns: list[str]) -> None:
    """Insert data into the table."""
    # Use backticks for column names in case they have special characters
    column_names: list[str] = [f"`{col}`" for col in columns]
    placeholders: LiteralString = ", ".join(["?" for _ in columns])
    insert_sql: str = f"INSERT INTO `{table_name}` ({', '.join(column_names)}) VALUES ({placeholders})"
    
    rows = []
    for item in data.values():
        row = []
        for col in columns:
            # Handle renamed columns (with _1, _2 suffixes)
            if '_' in col and col.split('_')[-1].isdigit():
                original_col: str = '_'.join(col.split('_')[:-1])
            else:
                original_col = col
            value = item.get(original_col)
            
            # Convert complex types to JSON strings
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            
            row.append(value)
        rows.append(row)
    
    cursor.executemany(insert_sql, rows)


def process_json_files(json_dir: Path, db_path: Path) -> None:
    """Process all JSON files and create SQLite database."""
    # Create database connection
    conn: sqlite3.Connection = sqlite3.connect(db_path)
    cursor: sqlite3.Cursor = conn.cursor()
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    json_path = Path(json_dir)
    json_files: list[Path] = list(json_path.glob("*.json"))
    
    print(f"Found {len(json_files)} JSON files to process...")
    
    for json_file in json_files:
        table_name: str = json_file.stem  # filename without extension
        print(f"\nProcessing {json_file.name} -> table '{table_name}'")
        
        # Load JSON data
        with open(json_file, 'r') as f:
            data = json.load(f)
        
        if not data:
            print(f"Warning: {json_file.name} is empty, skipping...")
            continue
        
        # Get all unique columns from all records, preserving order from first record
        # Start with the first record's column order
        first_record = next(iter(data.values()))
        columns = list(first_record.keys())
        
        # Add any additional columns from other records that aren't in the first record
        all_columns = set(columns)
        for item in data.values():
            for key in item.keys():
                if key not in all_columns:
                    columns.append(key)
                    all_columns.add(key)
        
        print(f"Original columns ({len(columns)}): {columns[:10]}...")  # Debug
        
        # Handle duplicate columns
        original_columns: list[str] = columns[:]
        columns: list[str] = handle_duplicate_columns(columns)
        
        if columns != original_columns:
            print(f"Renamed columns: {columns[:10]}...")  # Debug
        
        # Determine column types
        column_types: dict[str, str] = get_column_types(data)
        
        # Create table
        schema_sql: str = create_table_schema(table_name, columns, column_types)
        print(f"Creating table with {len(columns)} columns...")
        
        try:
            cursor.execute(schema_sql)
            
            # Insert data
            insert_data(cursor=cursor, table_name=table_name, data=data, columns=columns)
            print(f"Inserted {len(data)} records into '{table_name}'")
            
        except sqlite3.Error as e:
            print(f"Error processing {json_file.name}: {e}")
            continue
    
    # Create summary table with metadata
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS database_info (
            table_name TEXT PRIMARY KEY,
            record_count INTEGER,
            column_count INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    # Populate summary table
    for json_file in json_files:
        table_name = json_file.stem
        try:
            cursor.execute(f"SELECT COUNT(*) FROM `{table_name}`")
            record_count = cursor.fetchone()[0]
            
            cursor.execute(f"PRAGMA table_info(`{table_name}`)")
            column_count = len(cursor.fetchall())
            
            cursor.execute("""
                INSERT OR REPLACE INTO database_info (table_name, record_count, column_count)
                VALUES (?, ?, ?)
            """, (table_name, record_count, column_count))
        except sqlite3.Error:
            continue
    
    # Commit and close
    conn.commit()
    conn.close()
    
    print(f"\nDatabase created successfully: {db_path}")
    print(f"\nTotal tables: {len(json_files)}")


def main() -> None:
    THIS_DIR: Path = Path(__file__).parent.absolute()
    json_dir: Path = THIS_DIR.parent.absolute() / "json" /"sections"
    db_path: Path = THIS_DIR.parent.absolute() / "sql" / "data.db"
    
    if not os.path.exists(json_dir):
        print(f"Error: JSON directory not found: {json_dir}")
        return
    
    # Remove existing database
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"Removed existing database: {db_path}")
    
    # Process files
    process_json_files(json_dir=json_dir, db_path=db_path)
    
    # Show database info
    conn: sqlite3.Connection = sqlite3.connect(db_path)
    cursor: sqlite3.Cursor = conn.cursor()
    
    print("\n Database Summary:")
    cursor.execute("SELECT * FROM database_info ORDER BY table_name")
    for row in cursor.fetchall():
        print(f"   {row[0]}: {row[1]} records, {row[2]} columns")
    
    # Show available tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name != 'database_info'")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"\nAvailable tables: {', '.join(tables)}")
    
    conn.close()


if __name__ == "__main__":
    main()
