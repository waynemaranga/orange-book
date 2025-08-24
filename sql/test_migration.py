#!/usr/bin/env python3
"""Test script for PostgreSQL migration functionality."""

import sys
import sqlite3
from pathlib import Path

# Add the parent directory to sys.path to import the migrator
sys.path.append(str(Path(__file__).parent))

# Import the migrator class
from sql.migrate_to_postgres import PostgreSQLMigrator


def test_schema_conversion():
    """Test SQLite to PostgreSQL schema conversion."""
    print("Testing Schema Conversion")
    print("=" * 40)
    
    try:
        # Create a migrator instance (connection details don't matter for schema testing)
        pg_config = {'host': 'localhost', 'database': 'test', 'user': 'test', 'password': 'test'}
        migrator = PostgreSQLMigrator('sql/data.db', pg_config)
        
        # Test schema conversion for UB table
        print("\n1. Testing UB (Universal Beams) table schema:")
        sqlite_schema = migrator.get_sqlite_schema('UB')
        print(f"SQLite Schema: {sqlite_schema[:100]}...")
        
        pg_schema = migrator.convert_schema_to_postgres(sqlite_schema)
        print(f"PostgreSQL Schema: {pg_schema[:100]}...")
        
        # Test data structure
        print("\n2. Testing data structure for UB table:")
        data = migrator.get_table_data('UB')
        print(f"Number of rows: {len(data)}")
        if data:
            print(f"Sample columns: {list(data[0].keys())[:5]}...")
            print(f"Sample row: {dict(list(data[0].items())[:3])}")
        
        return True
        
    except Exception as e:
        print(f"Error during schema testing: {e}")
        return False


def test_data_access():
    """Test data access from SQLite database."""
    print("\nTesting Data Access")
    print("=" * 40)
    
    try:
        # Test direct SQLite access
        with sqlite3.connect('sql/data.db') as conn:
            cursor = conn.cursor()
            
            # Get table names
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            print(f"Found {len(tables)} tables: {tables[:5]}...")
            
            # Test a specific table
            if 'UB' in tables:
                cursor.execute("SELECT COUNT(*) FROM UB")
                count = cursor.fetchone()[0]
                print(f"UB table has {count} rows")
                
                # Get column info
                cursor.execute("PRAGMA table_info(UB)")
                columns = cursor.fetchall()
                print(f"UB table has {len(columns)} columns")
                print(f"First few columns: {[col[1] for col in columns[:5]]}")
        
        return True
        
    except Exception as e:
        print(f"Error during data access testing: {e}")
        return False


def test_dependency_check():
    """Test dependency availability."""
    print("\nTesting Dependencies")
    print("=" * 40)
    
    try:
        import psycopg2
        print("✓ psycopg2-binary is available")
        return True
    except ImportError:
        print("✗ psycopg2-binary is NOT available")
        print("  Install with: pip install psycopg2-binary")
        return False


def main():
    """Run all tests."""
    print("🧪 PostgreSQL Migration Script Tests")
    print("=" * 50)
    
    tests = [
        ("Dependency Check", test_dependency_check),
        ("Data Access", test_data_access),
        ("Schema Conversion", test_schema_conversion),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = result
            print(f"\n{test_name}: {'✓ PASSED' if result else '✗ FAILED'}")
        except Exception as e:
            print(f"\n{test_name}: ✗ FAILED - {e}")
            results[test_name] = False
    
    print("\n" + "=" * 50)
    print("Test Summary:")
    passed = sum(results.values())
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed!")
    else:
        print("⚠️  Some tests failed. Check the output above.")
    
    return 0 if passed == total else 1


if __name__ == '__main__':
    exit(main())
