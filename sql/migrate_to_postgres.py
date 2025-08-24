#!/usr/bin/env python3
"""
PostgreSQL Migration Script
Migrates data from SQLite to PostgreSQL for the structural sections database.

This script provides a complete migration utility to transfer all data from the
SQLite database to PostgreSQL, including schema conversion, data transfer, and
index creation for optimal performance.

Usage Examples:
    # Test PostgreSQL connection
    python sql/migrate_to_postgres.py --pg-database mydb --pg-user myuser --pg-password mypass --test-connection
    
    # List available tables in SQLite
    python sql/migrate_to_postgres.py --pg-database mydb --pg-user myuser --pg-password mypass --list-tables
    
    # Dry run to see what would be migrated
    python sql/migrate_to_postgres.py --pg-database mydb --pg-user myuser --pg-password mypass --dry-run
    
    # Migrate all tables
    python sql/migrate_to_postgres.py --pg-database structural_sections --pg-user postgres --pg-password password123
    
    # Migrate specific table only
    python sql/migrate_to_postgres.py --pg-database structural_sections --pg-user postgres --pg-password password123 --table UB

Prerequisites:
    - PostgreSQL server running and accessible
    - psycopg2-binary package installed: pip install psycopg2-binary
    - SQLite database file (default: sql/data.db)

Features:
    - Automatic schema conversion from SQLite to PostgreSQL
    - Data type mapping (INTEGER, REAL, TEXT, BOOLEAN)
    - Performance indexes on key columns
    - Error handling and rollback on failure
    - Progress reporting during migration
"""

import sqlite3
import json
import argparse
from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False


class PostgreSQLMigrator:
    """Migrate SQLite database to PostgreSQL."""
    
    def __init__(self, sqlite_path: str, pg_config: Dict[str, Any]):
        self.sqlite_path = sqlite_path
        self.pg_config = pg_config
        self._validate_requirements()
        
    def _validate_requirements(self):
        """Validate that required dependencies are available."""
        if not POSTGRESQL_AVAILABLE:
            raise ImportError(
                "psycopg2 not available. Install with: pip install psycopg2-binary\n"
                "Or on Ubuntu/Debian: sudo apt-get install python3-psycopg2"
            )
        
        # Check if SQLite database exists
        if not Path(self.sqlite_path).exists():
            raise FileNotFoundError(f"SQLite database not found: {self.sqlite_path}")
    
    def test_connection(self) -> bool:
        """Test PostgreSQL connection."""
        import psycopg2
        
        try:
            with psycopg2.connect(**self.pg_config) as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT version()")
                    version = cursor.fetchone()[0]
                    print(f"Connected to PostgreSQL: {version}")
                    return True
        except psycopg2.Error as e:
            print(f"PostgreSQL connection failed: {e}")
            return False
        
    def get_sqlite_schema(self, table_name: str) -> str:
        """Get table schema from SQLite."""
        with sqlite3.connect(self.sqlite_path) as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            result = cursor.fetchone()
            return result[0] if result else ""
    
    def convert_schema_to_postgres(self, sqlite_schema: str) -> str:
        """Convert SQLite schema to PostgreSQL compatible."""
        # Basic conversions - extend as needed
        pg_schema = sqlite_schema
        
        # Convert SQLite types to PostgreSQL types
        conversions = {
            'INTEGER': 'INTEGER',
            'REAL': 'DOUBLE PRECISION',
            'TEXT': 'TEXT',
            'BOOLEAN': 'BOOLEAN',
            'BLOB': 'BYTEA'
        }
        
        for sqlite_type, pg_type in conversions.items():
            pg_schema = pg_schema.replace(sqlite_type, pg_type)
        
        # Remove SQLite-specific syntax and replace with PostgreSQL
        pg_schema = pg_schema.replace('`', '"')  # Use PostgreSQL quotes
        
        # Handle PRIMARY KEY syntax differences
        if 'PRIMARY KEY' in pg_schema:
            # PostgreSQL handles PRIMARY KEY slightly differently for text columns
            pg_schema = pg_schema.replace('TEXT PRIMARY KEY', 'TEXT PRIMARY KEY')
        
        return pg_schema
    
    def get_table_data(self, table_name: str) -> List[Dict[str, Any]]:
        """Get all data from SQLite table."""
        with sqlite3.connect(self.sqlite_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name}")
            return [dict(row) for row in cursor.fetchall()]
    
    def create_postgres_table(self, pg_cursor, table_name: str, schema: str):
        """Create table in PostgreSQL."""
        try:
            pg_cursor.execute(f"DROP TABLE IF EXISTS {table_name} CASCADE")
            pg_cursor.execute(schema)
            print(f"Created table: {table_name}")
        except Exception as e:
            print(f"Error creating table {table_name}: {e}")
            raise
    
    def insert_data(self, pg_cursor, table_name: str, data: List[Dict[str, Any]]):
        """Insert data into PostgreSQL table."""
        if not data:
            return
        
        # Get column names from first row
        columns = list(data[0].keys())
        placeholders = ', '.join(['%s'] * len(columns))
        column_list = ', '.join([f'"{col}"' for col in columns])
        
        insert_sql = f'INSERT INTO {table_name} ({column_list}) VALUES ({placeholders})'
        
        try:
            for row in data:
                values = [row[col] for col in columns]
                pg_cursor.execute(insert_sql, values)
            print(f"Inserted {len(data)} rows into {table_name}")
            return len(data)
        except Exception as e:
            print(f"Error inserting data into {table_name}: {e}")
            raise
    
    def migrate_table(self, pg_cursor, table_name: str):
        """Migrate a single table from SQLite to PostgreSQL."""
        print(f"Migrating table: {table_name}")
        
        # Get schema and data
        schema = self.get_sqlite_schema(table_name)
        if not schema:
            print(f"Table {table_name} not found in SQLite")
            return 0
        
        data = self.get_table_data(table_name)
        
        # Convert schema
        pg_schema = self.convert_schema_to_postgres(schema)
        
        # Create table and insert data
        self.create_postgres_table(pg_cursor, table_name, pg_schema)
        return self.insert_data(pg_cursor, table_name, data)
    
    def migrate_all(self, exclude_tables: Optional[List[str]] = None):
        """Migrate all tables from SQLite to PostgreSQL."""
        if not POSTGRESQL_AVAILABLE:
            raise ImportError("psycopg2 not available. Install with: pip install psycopg2-binary")
        
        import psycopg2  # Import here when we know it's available
        
        exclude_tables = exclude_tables or ['sqlite_master', 'sqlite_sequence']
        
        # Get list of tables
        with sqlite3.connect(self.sqlite_path) as sqlite_conn:
            cursor = sqlite_conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall() if row[0] not in exclude_tables]
        
        print(f"Found {len(tables)} tables to migrate: {', '.join(tables)}")
        
        total_rows = 0
        migrated_tables = 0
        
        # Connect to PostgreSQL and migrate
        try:
            with psycopg2.connect(**self.pg_config) as pg_conn:
                with pg_conn.cursor() as pg_cursor:
                    for table in tables:
                        try:
                            rows_migrated = self.migrate_table(pg_cursor, table)
                            total_rows += rows_migrated or 0
                            migrated_tables += 1
                        except Exception as e:
                            print(f"Failed to migrate {table}: {e}")
                            continue
                    
                    # Create indexes for performance
                    self.create_indexes(pg_cursor)
                    
                    pg_conn.commit()
                    print(f"\nMigration Summary:")
                    print(f"  Tables migrated: {migrated_tables}/{len(tables)}")
                    print(f"  Total rows migrated: {total_rows}")
                    print("Migration completed successfully!")
        except psycopg2.Error as e:
            print(f"PostgreSQL connection error: {e}")
            raise
        except Exception as e:
            print(f"Unexpected error during migration: {e}")
            raise
    
    def create_indexes(self, pg_cursor):
        """Create performance indexes on key columns."""
        indexes = [
            # UB (Universal Beams) indexes
            "CREATE INDEX IF NOT EXISTS idx_ub_mass ON \"UB\"(mass_per_metre)",
            "CREATE INDEX IF NOT EXISTS idx_ub_height ON \"UB\"(h)",
            "CREATE INDEX IF NOT EXISTS idx_ub_inertia_yy ON \"UB\"(\"I_yy\")",
            "CREATE INDEX IF NOT EXISTS idx_ub_steel_grade ON \"UB\"(histar_fy)",
            "CREATE INDEX IF NOT EXISTS idx_ub_designation ON \"UB\"(designation)",
            
            # UC (Universal Columns) indexes
            "CREATE INDEX IF NOT EXISTS idx_uc_mass ON \"UC\"(mass_per_metre)",
            "CREATE INDEX IF NOT EXISTS idx_uc_inertia_yy ON \"UC\"(\"I_yy\")",
            "CREATE INDEX IF NOT EXISTS idx_uc_designation ON \"UC\"(designation)",
            
            # IPE indexes
            "CREATE INDEX IF NOT EXISTS idx_ipe_mass ON \"IPE\"(mass_per_metre)",
            "CREATE INDEX IF NOT EXISTS idx_ipe_inertia_yy ON \"IPE\"(\"I_yy\")",
            "CREATE INDEX IF NOT EXISTS idx_ipe_designation ON \"IPE\"(designation)",
            
            # HE indexes
            "CREATE INDEX IF NOT EXISTS idx_he_mass ON \"HE\"(mass_per_metre)",
            "CREATE INDEX IF NOT EXISTS idx_he_inertia_yy ON \"HE\"(\"I_yy\")",
            "CREATE INDEX IF NOT EXISTS idx_he_designation ON \"HE\"(designation)",
            
            # HD indexes
            "CREATE INDEX IF NOT EXISTS idx_hd_mass ON \"HD\"(mass_per_metre)",
            "CREATE INDEX IF NOT EXISTS idx_hd_inertia_yy ON \"HD\"(\"I_yy\")",
            "CREATE INDEX IF NOT EXISTS idx_hd_designation ON \"HD\"(designation)"
        ]
        
        created_count = 0
        for index_sql in indexes:
            try:
                pg_cursor.execute(index_sql)
                index_name = index_sql.split()[-1].split('(')[0]
                print(f"Created index: {index_name}")
                created_count += 1
            except Exception as e:
                print(f"Warning: Could not create index: {e}")
        
        print(f"Successfully created {created_count} indexes")


def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(description='Migrate SQLite database to PostgreSQL')
    parser.add_argument('--sqlite-db', default='sql/data.db',
                       help='Path to SQLite database (default: sql/data.db)')
    parser.add_argument('--pg-host', default='localhost',
                       help='PostgreSQL host (default: localhost)')
    parser.add_argument('--pg-port', type=int, default=5432,
                       help='PostgreSQL port (default: 5432)')
    parser.add_argument('--pg-database', required=True,
                       help='PostgreSQL database name (required)')
    parser.add_argument('--pg-user', required=True,
                       help='PostgreSQL username (required)')
    parser.add_argument('--pg-password', required=True,
                       help='PostgreSQL password (required)')
    parser.add_argument('--table', help='Migrate specific table only')
    parser.add_argument('--test-connection', action='store_true',
                       help='Test PostgreSQL connection and exit')
    parser.add_argument('--list-tables', action='store_true',
                       help='List SQLite tables and exit')
    parser.add_argument('--dry-run', action='store_true',
                       help='Show what would be migrated without executing')
    
    args = parser.parse_args()
    
    pg_config = {
        'host': args.pg_host,
        'port': args.pg_port,
        'database': args.pg_database,
        'user': args.pg_user,
        'password': args.pg_password
    }
    
    try:
        migrator = PostgreSQLMigrator(args.sqlite_db, pg_config)
    except (ImportError, FileNotFoundError) as e:
        print(f"Error: {e}")
        return 1
    
    # Handle special actions
    if args.test_connection:
        return 0 if migrator.test_connection() else 1
    
    if args.list_tables:
        with sqlite3.connect(args.sqlite_db) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            print(f"Tables in {args.sqlite_db}:")
            for table in tables:
                print(f"  - {table}")
        return 0
    
    if args.dry_run:
        with sqlite3.connect(args.sqlite_db) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall() 
                     if row[0] not in ['sqlite_master', 'sqlite_sequence']]
            
            if args.table:
                if args.table in tables:
                    print(f"Would migrate table: {args.table}")
                else:
                    print(f"Table '{args.table}' not found in SQLite database")
                    return 1
            else:
                print(f"Would migrate {len(tables)} tables:")
                for table in tables:
                    print(f"  - {table}")
        return 0
    
    # Test connection first
    if not migrator.test_connection():
        print("Failed to connect to PostgreSQL. Please check your connection parameters.")
        return 1
    
    try:
        if args.table:
            if not POSTGRESQL_AVAILABLE:
                raise ImportError("psycopg2 not available. Install with: pip install psycopg2-binary")
            
            import psycopg2  # Import here when we know it's available
            
            with psycopg2.connect(**pg_config) as pg_conn:
                with pg_conn.cursor() as pg_cursor:
                    migrator.migrate_table(pg_cursor, args.table)
                pg_conn.commit()
        else:
            migrator.migrate_all()
        
        print("\nMigration completed! You can now use:")
        print(f"python sql/database_explorer.py --db-type postgresql --database {args.pg_database} --host {args.pg_host} --username {args.pg_user} --password {args.pg_password} --action info")
        
    except Exception as e:
        print(f"Migration failed: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
