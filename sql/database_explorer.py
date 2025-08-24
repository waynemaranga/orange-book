#!/usr/bin/env python3
"""
Advanced Database Explorer for Structural Sections
Supports both SQLite and PostgreSQL with enhanced analytics and reporting.
"""

import sqlite3
import pandas as pd
import json
import argparse
import sys
from pathlib import Path
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass
from contextlib import contextmanager

try:
    import psycopg2
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False


@dataclass
class DatabaseConfig:
    """Database connection configuration."""
    db_type: str  # 'sqlite' or 'postgresql'
    database: str
    host: Optional[str] = None
    port: Optional[int] = None
    username: Optional[str] = None
    password: Optional[str] = None
    schema: Optional[str] = 'public'


class DatabaseExplorer:
    """Advanced database explorer with cross-database compatibility."""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection = None
        
    @contextmanager
    def get_connection(self):
        """Get database connection with proper cleanup."""
        conn = None
        try:
            if self.config.db_type == 'sqlite':
                conn = sqlite3.connect(self.config.database)
                conn.row_factory = sqlite3.Row
            elif self.config.db_type == 'postgresql':
                if not POSTGRESQL_AVAILABLE:
                    raise ImportError("psycopg2 not available. Install with: pip install psycopg2-binary")
                conn = psycopg2.connect(
                    host=self.config.host,
                    port=self.config.port,
                    database=self.config.database,
                    user=self.config.username,
                    password=self.config.password
                )
            else:
                raise ValueError(f"Unsupported database type: {self.config.db_type}")
            
            yield conn
            
        except Exception as e:
            print(f"Database connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> pd.DataFrame:
        """Execute query and return results as DataFrame."""
        with self.get_connection() as conn:
            try:
                df = pd.read_sql_query(query, conn, params=params)
                return df
            except Exception as e:
                print(f"Query execution error: {e}")
                print(f"Query: {query}")
                raise
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get comprehensive database information."""
        info = {}
        
        # Get table list
        if self.config.db_type == 'sqlite':
            tables_query = "SELECT name FROM sqlite_master WHERE type='table'"
        else:  # postgresql
            tables_query = f"""
                SELECT table_name as name 
                FROM information_schema.tables 
                WHERE table_schema = '{self.config.schema}'
            """
        
        tables_df = self.execute_query(tables_query)
        info['tables'] = tables_df['name'].tolist()
        
        # Get table sizes
        table_sizes = {}
        for table in info['tables']:
            try:
                size_query = f"SELECT COUNT(*) as count FROM {table}"
                result = self.execute_query(size_query)
                table_sizes[table] = result.iloc[0]['count']
            except:
                table_sizes[table] = 0
        
        info['table_sizes'] = table_sizes
        info['total_records'] = sum(table_sizes.values())
        
        return info
    
    def analyze_section_distribution(self) -> pd.DataFrame:
        """Analyze distribution of sections across all tables."""
        query = """
        WITH table_stats AS (
            SELECT 'UB' as table_name, COUNT(*) as record_count FROM UB
            UNION ALL SELECT 'UC', COUNT(*) FROM UC
            UNION ALL SELECT 'IPE', COUNT(*) FROM IPE
            UNION ALL SELECT 'HE', COUNT(*) FROM HE
            UNION ALL SELECT 'HD', COUNT(*) FROM HD
            UNION ALL SELECT 'PFC', COUNT(*) FROM PFC
            UNION ALL SELECT 'L_EQUAL', COUNT(*) FROM L_EQUAL
            UNION ALL SELECT 'L_UNEQUAL', COUNT(*) FROM L_UNEQUAL
            UNION ALL SELECT 'L_EQUAL_B2B', COUNT(*) FROM L_EQUAL_B2B
            UNION ALL SELECT 'L_UNEQUAL_B2B', COUNT(*) FROM L_UNEQUAL_B2B
            UNION ALL SELECT 'UPN', COUNT(*) FROM UPN
            UNION ALL SELECT 'UPE', COUNT(*) FROM UPE
            UNION ALL SELECT 'Sigma', COUNT(*) FROM Sigma
            UNION ALL SELECT 'Zed', COUNT(*) FROM Zed
            UNION ALL SELECT 'HL_HLZ', COUNT(*) FROM HL_HLZ
            UNION ALL SELECT 'HP', COUNT(*) FROM HP
            UNION ALL SELECT 'UBP', COUNT(*) FROM UBP
        )
        SELECT 
            table_name,
            record_count,
            ROUND(100.0 * record_count / SUM(record_count) OVER(), 2) as percentage
        FROM table_stats 
        WHERE record_count > 0
        ORDER BY record_count DESC
        """
        return self.execute_query(query)
    
    def find_optimal_sections(self, 
                            min_mass: Optional[float] = None, 
                            max_mass: Optional[float] = None,
                            min_height: Optional[float] = None, 
                            max_height: Optional[float] = None,
                            min_inertia: Optional[float] = None,
                            steel_grade: Optional[str] = None,
                            section_types: Optional[List[str]] = None) -> pd.DataFrame:
        """Find sections based on engineering criteria."""
        
        if section_types is None:
            section_types = ['UB', 'UC', 'IPE', 'HE']
        
        conditions = []
        if min_mass: conditions.append(f"mass_per_metre >= {min_mass}")
        if max_mass: conditions.append(f"mass_per_metre <= {max_mass}")
        if min_height: conditions.append(f"h >= {min_height}")
        if max_height: conditions.append(f"h <= {max_height}")
        if min_inertia: conditions.append(f"I_yy >= {min_inertia}")
        if steel_grade == 'S460': conditions.append("histar_fy = 1")
        elif steel_grade == 'S355': conditions.append("histar_fy = 0")
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        unions = []
        for section_type in section_types:
            query_part = f"""
            SELECT 
                '{section_type}' as type, 
                designation, 
                mass_per_metre, 
                h, 
                b, 
                I_yy, 
                histar_fy,
                CASE WHEN histar_fy = 1 THEN 'S460' ELSE 'S355' END as steel_grade,
                ROUND(CAST(I_yy AS REAL) / mass_per_metre, 2) as efficiency_ratio
            FROM {section_type}
            WHERE {where_clause}
            """
            unions.append(query_part)
        
        full_query = " UNION ALL ".join(unions) + " ORDER BY efficiency_ratio DESC"
        
        return self.execute_query(full_query)
    
    def calculate_section_properties(self, designation: str, section_type: str) -> Dict[str, Any]:
        """Calculate derived properties for a specific section."""
        query = f"""
        SELECT * FROM {section_type} WHERE designation = ?
        """
        
        result = self.execute_query(query, (designation,))
        if result.empty:
            return {}
        
        section = result.iloc[0]
        
        # Calculate derived properties
        properties = {
            'basic_info': {
                'designation': section.get('designation'),
                'type': section_type,
                'mass_per_metre': section.get('mass_per_metre'),
                'steel_grade': 'S460' if section.get('histar_fy') else 'S355'
            },
            'dimensions': {
                'height': section.get('h'),
                'width': section.get('b'),
                'web_thickness': section.get('tw'),
                'flange_thickness': section.get('tf')
            },
            'section_properties': {
                'Iyy': section.get('I_yy'),
                'Izz': section.get('I_zz'),
                'area': section.get('A')
            }
        }
        
        # Calculate derived values
        if section.get('I_yy') and section.get('h'):
            properties['derived'] = {
                'section_modulus_y': round(float(section['I_yy']) * 2 / section['h'], 2),
                'efficiency_ratio': round(float(section['I_yy']) / section['mass_per_metre'], 2)
            }
            
            # Approximate moment capacity
            fy = 460 if section.get('histar_fy') else 355
            properties['derived']['moment_capacity_kNm'] = round(
                float(section['I_yy']) * 2 * fy / (section['h'] * 1000), 2
            )
        
        return properties
    
    def data_quality_report(self) -> pd.DataFrame:
        """Generate data quality and completeness report."""
        query = """
        WITH data_completeness AS (
            SELECT 'UB' as table_name,
                   COUNT(*) as total_records,
                   COUNT(mass_per_metre) as has_mass,
                   COUNT(h) as has_height,
                   COUNT(b) as has_width,
                   COUNT(I_yy) as has_I_yy
            FROM UB
            UNION ALL
            SELECT 'UC', COUNT(*), COUNT(mass_per_metre), COUNT(h), COUNT(b), COUNT(I_yy) FROM UC
            UNION ALL
            SELECT 'IPE', COUNT(*), COUNT(mass_per_metre), COUNT(h), COUNT(b), COUNT(I_yy) FROM IPE
            UNION ALL
            SELECT 'HE', COUNT(*), COUNT(mass_per_metre), COUNT(h), COUNT(b), COUNT(I_yy) FROM HE
        )
        SELECT 
            table_name,
            total_records,
            ROUND(100.0 * has_mass / total_records, 1) as mass_completeness,
            ROUND(100.0 * has_height / total_records, 1) as height_completeness,
            ROUND(100.0 * has_width / total_records, 1) as width_completeness,
            ROUND(100.0 * has_I_yy / total_records, 1) as inertia_completeness
        FROM data_completeness
        ORDER BY total_records DESC
        """
        return self.execute_query(query)
    
    def export_results(self, data: pd.DataFrame, filename: str, format: str = 'csv'):
        """Export results to various formats."""
        output_path = Path(filename)
        
        if format.lower() == 'csv':
            data.to_csv(output_path, index=False)
        elif format.lower() == 'json':
            data.to_json(output_path, orient='records', indent=2)
        elif format.lower() == 'excel':
            data.to_excel(output_path, index=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        print(f"Results exported to {output_path}")


def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(description='Advanced Structural Sections Database Explorer')
    parser.add_argument('--db-type', choices=['sqlite', 'postgresql'], default='sqlite',
                       help='Database type')
    parser.add_argument('--database', default='sql/data.db',
                       help='Database name/path')
    parser.add_argument('--host', help='Database host (PostgreSQL only)')
    parser.add_argument('--port', type=int, help='Database port (PostgreSQL only)')
    parser.add_argument('--username', help='Database username (PostgreSQL only)')
    parser.add_argument('--password', help='Database password (PostgreSQL only)')
    
    parser.add_argument('--action', choices=[
        'info', 'distribution', 'search', 'properties', 'quality'
    ], default='info', help='Action to perform')
    
    # Search parameters
    parser.add_argument('--min-mass', type=float, help='Minimum mass per metre')
    parser.add_argument('--max-mass', type=float, help='Maximum mass per metre')
    parser.add_argument('--min-height', type=float, help='Minimum height')
    parser.add_argument('--max-height', type=float, help='Maximum height')
    parser.add_argument('--min-inertia', type=float, help='Minimum moment of inertia')
    parser.add_argument('--steel-grade', choices=['S355', 'S460'], help='Steel grade')
    parser.add_argument('--section-types', nargs='+', help='Section types to search')
    
    # Section properties
    parser.add_argument('--designation', help='Section designation for properties')
    parser.add_argument('--section-type', help='Section type for properties')
    
    # Output options
    parser.add_argument('--output', help='Output file path')
    parser.add_argument('--format', choices=['csv', 'json', 'excel'], default='csv',
                       help='Output format')
    
    args = parser.parse_args()
    
    # Create database config
    config = DatabaseConfig(
        db_type=args.db_type,
        database=args.database,
        host=args.host,
        port=args.port,
        username=args.username,
        password=args.password
    )
    
    explorer = DatabaseExplorer(config)
    
    try:
        if args.action == 'info':
            info = explorer.get_database_info()
            print(f"Database Info:")
            print(f"Total tables: {len(info['tables'])}")
            print(f"Total records: {info['total_records']}")
            print("\nTable sizes:")
            for table, size in sorted(info['table_sizes'].items(), key=lambda x: x[1], reverse=True):
                print(f"  {table}: {size:,} records")
        
        elif args.action == 'distribution':
            df = explorer.analyze_section_distribution()
            print("Section Distribution:")
            print(df.to_string(index=False))
            if args.output:
                explorer.export_results(df, args.output, args.format)
        
        elif args.action == 'search':
            df = explorer.find_optimal_sections(
                min_mass=args.min_mass,
                max_mass=args.max_mass,
                min_height=args.min_height,
                max_height=args.max_height,
                min_inertia=args.min_inertia,
                steel_grade=args.steel_grade,
                section_types=args.section_types
            )
            print(f"Found {len(df)} sections matching criteria:")
            print(df.head(20).to_string(index=False))
            if args.output:
                explorer.export_results(df, args.output, args.format)
        
        elif args.action == 'properties':
            if not args.designation or not args.section_type:
                print("Error: --designation and --section-type required for properties action")
                sys.exit(1)
            
            props = explorer.calculate_section_properties(args.designation, args.section_type)
            print(f"Properties for {args.designation} ({args.section_type}):")
            print(json.dumps(props, indent=2))
        
        elif args.action == 'quality':
            df = explorer.data_quality_report()
            print("Data Quality Report:")
            print(df.to_string(index=False))
            if args.output:
                explorer.export_results(df, args.output, args.format)
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
