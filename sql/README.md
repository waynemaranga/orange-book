# Advanced Explorer

This suite provides robust, cross-database tools for exploring and analyzing structural steel sections data. It supports both SQLite and PostgreSQL with advanced features for engineering analysis.

## Features

### Cross-Database Compatibility
SQLite for local database files (default) and PostgreSQL for database server support; Automatic query adaptation for different SQL dialects

### Advanced Analytics
Mimics section distribution analysis, mass and dimensional statistics, moment of inertia efficiency calculations, steel grade availability analysis, data quality and completeness reports

### Powerful Search Capabilities
Multi-criteria section search, engineering-based filtering, efficiency ratio calculations, parametric section selection

### Engineering Calculations
Section modulus calculations, approximate moment capacity, height-to-width ratio analysis, material efficiency metrics

## Quick Start

### 1. Basic Database Exploration (SQLite)

```bash
# Get database overview
python sql/database_explorer.py --action info

# Analyze section distribution
python sql/database_explorer.py --action distribution

# Data quality report
python sql/database_explorer.py --action quality
```

### 2. Advanced Section Search

```bash
# Find medium-weight, high-strength sections
python sql/database_explorer.py --action search \
    --min-mass 100 --max-mass 300 \
    --min-height 400 --max-height 600 \
    --steel-grade S460 \
    --output results.csv

# Search specific section types
python sql/database_explorer.py --action search \
    --section-types UB UC IPE \
    --min-inertia 20000 \
    --output efficient_sections.json --format json
```

### 3. Section Properties Analysis

```bash
# Get detailed properties for specific section
python sql/database_explorer.py --action properties \
    --designation "UB533x210x92" \
    --section-type UB
```

### 4. PostgreSQL Usage

```bash
# Connect to PostgreSQL database
python sql/database_explorer.py \
    --db-type postgresql \
    --database structural_sections \
    --host localhost \
    --username engineer \
    --password your_password \
    --action info
```

## SQL File Usage

The `explore_database.sql` file contains comprehensive queries that work on both SQLite and PostgreSQL:

### SQLite Usage
```bash
# Execute all queries
sqlite3 sql/data.db < sql/explore_database.sql

# Interactive exploration
sqlite3 sql/data.db
.read sql/explore_database.sql
```

### PostgreSQL Usage
```bash
# Execute queries
psql -d structural_sections -f sql/explore_database.sql

# Interactive mode
psql -d structural_sections
\i sql/explore_database.sql
```

## Key SQL Query Categories

### 1. Database Overview
- Table sizes and record counts
- Data distribution analysis
- Schema information

### 2. Section Analytics
```sql
-- Mass distribution across section types
-- Efficiency ratio calculations
-- Steel grade availability
```

### 3. Engineering Calculations
```sql
-- Section modulus approximations
-- Moment capacity estimates
-- Dimensional analysis
```

### 4. Data Quality Checks
```sql
-- Missing data identification
-- Completeness percentages
-- Data validation queries
```

## Installation Requirements

### Basic Setup (SQLite only)
```bash
pip install pandas sqlite3
```

### Full Setup (PostgreSQL support)
```bash
pip install pandas psycopg2-binary
```

### Optional Dependencies
```bash
pip install openpyxl  # For Excel export
```

## Configuration

### Environment Variables (PostgreSQL)
```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=structural_sections
export DB_USER=engineer
export DB_PASSWORD=your_password
```

### Database Setup for PostgreSQL

1. Create Database:
```sql
CREATE DATABASE structural_sections;
```

2. Import Data: Use the provided migration scripts or adapt the SQLite schema:
```bash
python sql/migrate_to_postgres.py
```

## Advanced Usage Examples

### 1. Beam Selection for Specific Loading
```python
from sql.database_explorer import DatabaseExplorer, DatabaseConfig

config = DatabaseConfig(db_type='sqlite', database='sql/data.db')
explorer = DatabaseExplorer(config)

# Find beams for 500kN load with 8m span
optimal_sections = explorer.find_optimal_sections(
    min_inertia=50000,  # Minimum I for deflection
    max_mass=200,       # Weight limit
    section_types=['UB', 'IPE'],
    steel_grade='S355'
)
```

### 2. Steel Grade Comparison
```sql
-- Compare S355 vs S460 availability
SELECT 
    section_type,
    total_sections,
    high_strength_percentage
FROM high_strength_analysis
ORDER BY high_strength_percentage DESC;
```

### 3. Efficiency Analysis
```sql
-- Find most efficient sections (highest I/mass ratio)
SELECT type, designation, efficiency_ratio
FROM efficiency_ranking
WHERE efficiency_ratio > 1000
ORDER BY efficiency_ratio DESC;
```

## Performance Tips

### 1. Indexing (PostgreSQL)
```sql
CREATE INDEX idx_mass ON UB(mass_per_metre);
CREATE INDEX idx_inertia ON UB(I_yy);
CREATE INDEX idx_dimensions ON UB(h, b);
```

### 2. Query Optimization
- Use specific section types in searches
- Apply filters early in WHERE clauses
- Limit result sets for large queries

### 3. Memory Management
- Use pagination for large result sets
- Export to files for extensive analysis
- Consider database views for frequent queries

## Output Formats

### CSV Export
```bash
--output results.csv --format csv
```

### JSON Export
```bash
--output results.json --format json
```

### Excel Export
```bash
--output results.xlsx --format excel
```

## Troubleshooting

### Common Issues

1. PostgreSQL Connection Failed
   - Check connection parameters
   - Verify database exists
   - Ensure psycopg2 is installed

2. Missing Tables
   - Run database migration scripts
   - Check table names case sensitivity
   - Verify schema in PostgreSQL

3. Query Performance
   - Add appropriate indexes
   - Use LIMIT for large queries
   - Consider query optimization

### Debug Mode
```bash
python sql/database_explorer.py --action info --debug
```

## Contributing

### Adding New Features
1. Extend the `DatabaseExplorer` class
2. Add corresponding SQL queries
3. Update CLI arguments
4. Add tests and documentation

### Query Development
- Test queries on both SQLite and PostgreSQL
- Use portable SQL syntax
- Document any database-specific features

## License

MIT. See [`LICENSE.md`](../LICENSE.md) file for details.