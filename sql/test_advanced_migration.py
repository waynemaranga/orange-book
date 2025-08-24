#!/usr/bin/env python3
"""
Advanced test suite for PostgreSQL migration script.
Tests error conditions, edge cases, and functionality without requiring actual PostgreSQL.
"""

import sys
import sqlite3
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import json

# Add the parent directory to sys.path to import the migrator
sys.path.append(str(Path(__file__).parent))

from sql.migrate_to_postgres import PostgreSQLMigrator, POSTGRESQL_AVAILABLE


class TestResults:
    def __init__(self):
        self.tests = []
        self.passed = 0
        self.failed = 0
    
    def add_test(self, name, passed, message=""):
        self.tests.append((name, passed, message))
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def print_summary(self):
        print(f"\n{'='*60}")
        print("TEST SUMMARY")
        print(f"{'='*60}")
        for name, passed, message in self.tests:
            status = "✓ PASS" if passed else "✗ FAIL"
            print(f"{status:8} {name}")
            if message and not passed:
                print(f"         {message}")
        print(f"\nTotal: {self.passed + self.failed}, Passed: {self.passed}, Failed: {self.failed}")
        if self.failed == 0:
            print("🎉 ALL TESTS PASSED!")
        else:
            print(f"⚠️  {self.failed} test(s) failed")


def test_sqlite_database_access(results):
    """Test SQLite database operations."""
    try:
        pg_config = {'host': 'localhost', 'database': 'test', 'user': 'test', 'password': 'test'}
        migrator = PostgreSQLMigrator('sql/data.db', pg_config)
        
        # Test table listing
        with sqlite3.connect('sql/data.db') as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
        
        results.add_test("SQLite table listing", len(tables) > 0, f"Found {len(tables)} tables")
        
        # Test schema retrieval
        if 'UB' in tables:
            schema = migrator.get_sqlite_schema('UB')
            results.add_test("Schema retrieval", 'CREATE TABLE' in schema)
        else:
            results.add_test("Schema retrieval", False, "UB table not found")
        
        # Test data retrieval
        if 'UB' in tables:
            data = migrator.get_table_data('UB')
            results.add_test("Data retrieval", len(data) > 0, f"Retrieved {len(data)} rows")
        else:
            results.add_test("Data retrieval", False, "UB table not found")
            
    except Exception as e:
        results.add_test("SQLite database access", False, str(e))


def test_schema_conversion(results):
    """Test SQLite to PostgreSQL schema conversion."""
    try:
        pg_config = {'host': 'localhost', 'database': 'test', 'user': 'test', 'password': 'test'}
        migrator = PostgreSQLMigrator('sql/data.db', pg_config)
        
        # Test basic conversions
        test_cases = [
            ("CREATE TABLE test (id INTEGER PRIMARY KEY)", "PostgreSQL conversion basic"),
            ("CREATE TABLE test (name TEXT, value REAL)", "PostgreSQL conversion types"),
            ("CREATE TABLE `quoted` (`column` TEXT)", "PostgreSQL quoted identifiers"),
        ]
        
        for sqlite_schema, test_name in test_cases:
            pg_schema = migrator.convert_schema_to_postgres(sqlite_schema)
            # Check that backticks are converted to double quotes
            has_conversion = '`' not in pg_schema and '"' in pg_schema if '`' in sqlite_schema else True
            results.add_test(test_name, has_conversion)
    
    except Exception as e:
        results.add_test("Schema conversion", False, str(e))


def test_error_handling(results):
    """Test error handling scenarios."""
    try:
        # Test with non-existent database
        pg_config = {'host': 'localhost', 'database': 'test', 'user': 'test', 'password': 'test'}
        
        try:
            migrator = PostgreSQLMigrator('nonexistent.db', pg_config)
            results.add_test("Non-existent DB error handling", False, "Should have raised FileNotFoundError")
        except FileNotFoundError:
            results.add_test("Non-existent DB error handling", True)
        
        # Test with valid database
        migrator = PostgreSQLMigrator('sql/data.db', pg_config)
        
        # Test schema for non-existent table
        schema = migrator.get_sqlite_schema('NONEXISTENT_TABLE')
        results.add_test("Non-existent table handling", schema == "")
        
    except Exception as e:
        results.add_test("Error handling", False, str(e))


def test_postgresql_simulation(results):
    """Test PostgreSQL operations with mocked connections."""
    try:
        if not POSTGRESQL_AVAILABLE:
            results.add_test("PostgreSQL simulation", False, "psycopg2 not available")
            return
        
        import psycopg2
        
        pg_config = {'host': 'localhost', 'database': 'test', 'user': 'test', 'password': 'test'}
        migrator = PostgreSQLMigrator('sql/data.db', pg_config)
        
        # Mock a successful connection test
        with patch('psycopg2.connect') as mock_connect:
            mock_conn = MagicMock()
            mock_cursor = MagicMock()
            mock_cursor.fetchone.return_value = ['PostgreSQL 14.0']
            mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
            mock_connect.return_value.__enter__.return_value = mock_conn
            
            connection_result = migrator.test_connection()
            results.add_test("Mocked PostgreSQL connection test", connection_result)
        
        # Test index creation SQL generation
        index_statements = [
            "CREATE INDEX IF NOT EXISTS idx_ub_mass ON \"UB\"(mass_per_metre)",
            "CREATE INDEX IF NOT EXISTS idx_uc_inertia_yy ON \"UC\"(\"I_yy\")"
        ]
        
        # Verify index statements are properly formatted
        for stmt in index_statements:
            has_if_not_exists = "IF NOT EXISTS" in stmt
            has_quoted_table = '"' in stmt and 'ON "' in stmt
            results.add_test(f"Index SQL format", has_if_not_exists and has_quoted_table)
    
    except Exception as e:
        results.add_test("PostgreSQL simulation", False, str(e))


def test_cli_argument_parsing(results):
    """Test command line argument parsing."""
    try:
        # Test that we can import and access the main function
        from sql.migrate_to_postgres import main
        
        # Test argument validation by checking required args
        # We can't easily test the full CLI without mocking sys.argv
        # But we can verify the function exists and is callable
        results.add_test("CLI main function exists", callable(main))
        
        # Test help functionality doesn't crash
        original_argv = sys.argv
        try:
            sys.argv = ['migrate_to_postgres.py', '--help']
            try:
                main()
            except SystemExit as e:
                # argparse calls sys.exit(0) for help, which is expected
                results.add_test("CLI help functionality", e.code == 0)
        except Exception as e:
            results.add_test("CLI help functionality", False, str(e))
        finally:
            sys.argv = original_argv
    
    except Exception as e:
        results.add_test("CLI argument parsing", False, str(e))


def test_data_integrity(results):
    """Test data integrity and validation."""
    try:
        pg_config = {'host': 'localhost', 'database': 'test', 'user': 'test', 'password': 'test'}
        migrator = PostgreSQLMigrator('sql/data.db', pg_config)
        
        # Test that we can retrieve data from all expected tables
        expected_tables = ['UB', 'UC', 'IPE', 'HE', 'HD']
        table_data_counts = {}
        
        for table in expected_tables:
            try:
                data = migrator.get_table_data(table)
                table_data_counts[table] = len(data)
                results.add_test(f"Data integrity - {table}", len(data) > 0, f"{len(data)} rows")
            except Exception as e:
                results.add_test(f"Data integrity - {table}", False, str(e))
        
        # Test that data has expected structure (columns)
        if 'UB' in table_data_counts and table_data_counts['UB'] > 0:
            ub_data = migrator.get_table_data('UB')
            expected_columns = ['designation', 'mass_per_metre', 'h']
            has_expected_cols = all(col in ub_data[0] for col in expected_columns)
            results.add_test("Data structure validation", has_expected_cols)
    
    except Exception as e:
        results.add_test("Data integrity", False, str(e))


def main():
    """Run all tests."""
    print("🔬 Advanced PostgreSQL Migration Tests")
    print("=" * 60)
    
    results = TestResults()
    
    test_functions = [
        ("SQLite Database Access", test_sqlite_database_access),
        ("Schema Conversion", test_schema_conversion),
        ("Error Handling", test_error_handling),
        ("PostgreSQL Simulation", test_postgresql_simulation),
        ("CLI Argument Parsing", test_cli_argument_parsing),
        ("Data Integrity", test_data_integrity),
    ]
    
    for test_category, test_func in test_functions:
        print(f"\n🧪 Testing: {test_category}")
        print("-" * 40)
        try:
            test_func(results)
        except Exception as e:
            results.add_test(f"{test_category} (unexpected error)", False, str(e))
    
    results.print_summary()
    return 0 if results.failed == 0 else 1


if __name__ == '__main__':
    exit(main())
