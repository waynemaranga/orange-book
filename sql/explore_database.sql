/*
 * Advanced Structural Sections Database Explorer
 * Compatible with SQLite and PostgreSQL
 * 
 * Features:
 * - Cross-database compatibility
 * - Advanced analytics and statistics
 * - Performance optimization queries
 * - Data quality checks
 * - Engineering calculations
 * - Flexible search and filtering
 */

-- ============================================================================
-- DATABASE INFORMATION AND METADATA
-- ============================================================================

-- SQLite: Show all tables (comment out for PostgreSQL)
-- .tables

-- PostgreSQL: Show all tables (uncomment for PostgreSQL)
-- SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';

-- Universal database information query
-- Works on both SQLite and PostgreSQL
SELECT 
    CASE 
        WHEN EXISTS (SELECT 1 FROM database_info LIMIT 1) THEN 'database_info table exists'
        ELSE 'Using direct table queries'
    END as info_source;

-- Database overview with table sizes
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
ORDER BY record_count DESC;

-- Total statistics
SELECT 
    'Total Records' as metric, 
    (SELECT SUM(record_count) FROM (
        SELECT COUNT(*) as record_count FROM UB
        UNION ALL SELECT COUNT(*) FROM UC
        UNION ALL SELECT COUNT(*) FROM IPE
        UNION ALL SELECT COUNT(*) FROM HE
        UNION ALL SELECT COUNT(*) FROM HD
        UNION ALL SELECT COUNT(*) FROM PFC
        UNION ALL SELECT COUNT(*) FROM L_EQUAL
        UNION ALL SELECT COUNT(*) FROM L_UNEQUAL
        UNION ALL SELECT COUNT(*) FROM L_EQUAL_B2B
        UNION ALL SELECT COUNT(*) FROM L_UNEQUAL_B2B
        UNION ALL SELECT COUNT(*) FROM UPN
        UNION ALL SELECT COUNT(*) FROM UPE
        UNION ALL SELECT COUNT(*) FROM Sigma
        UNION ALL SELECT COUNT(*) FROM Zed
        UNION ALL SELECT COUNT(*) FROM HL_HLZ
        UNION ALL SELECT COUNT(*) FROM HP
        UNION ALL SELECT COUNT(*) FROM UBP
    )) as value;

-- ============================================================================
-- ADVANCED SECTION ANALYSIS
-- ============================================================================

-- Mass distribution analysis across all section types
WITH mass_analysis AS (
    SELECT 'UB' as section_type, mass_per_metre, h, b FROM UB WHERE mass_per_metre IS NOT NULL
    UNION ALL SELECT 'UC', mass_per_metre, h, b FROM UC WHERE mass_per_metre IS NOT NULL
    UNION ALL SELECT 'IPE', mass_per_metre, h, b FROM IPE WHERE mass_per_metre IS NOT NULL
    UNION ALL SELECT 'HE', mass_per_metre, h, b FROM HE WHERE mass_per_metre IS NOT NULL
    UNION ALL SELECT 'HD', mass_per_metre, h, b FROM HD WHERE mass_per_metre IS NOT NULL
    UNION ALL SELECT 'PFC', mass_per_metre, h, b FROM PFC WHERE mass_per_metre IS NOT NULL
),
percentiles AS (
    SELECT 
        section_type,
        COUNT(*) as count,
        ROUND(MIN(mass_per_metre), 2) as min_mass,
        ROUND(MAX(mass_per_metre), 2) as max_mass,
        ROUND(AVG(mass_per_metre), 2) as avg_mass,
        -- SQLite/PostgreSQL compatible median approximation
        ROUND((SELECT mass_per_metre FROM mass_analysis m2 
               WHERE m2.section_type = ma.section_type 
               ORDER BY mass_per_metre 
               LIMIT 1 OFFSET (COUNT(*)/2)), 2) as median_mass
    FROM mass_analysis ma
    GROUP BY section_type
)
SELECT * FROM percentiles ORDER BY avg_mass DESC;

-- ============================================================================
-- STRUCTURAL PROPERTY ANALYTICS
-- ============================================================================

-- Moment of inertia rankings (I_yy) - top performers
WITH inertia_ranking AS (
    SELECT 'UB' as type, designation, mass_per_metre, I_yy, 
           ROUND(CAST(I_yy AS REAL) / mass_per_metre, 2) as efficiency_ratio
    FROM UB WHERE I_yy IS NOT NULL AND mass_per_metre > 0
    UNION ALL
    SELECT 'UC', designation, mass_per_metre, I_yy, 
           ROUND(CAST(I_yy AS REAL) / mass_per_metre, 2)
    FROM UC WHERE I_yy IS NOT NULL AND mass_per_metre > 0
    UNION ALL
    SELECT 'IPE', designation, mass_per_metre, I_yy, 
           ROUND(CAST(I_yy AS REAL) / mass_per_metre, 2)
    FROM IPE WHERE I_yy IS NOT NULL AND mass_per_metre > 0
    UNION ALL
    SELECT 'HE', designation, mass_per_metre, I_yy, 
           ROUND(CAST(I_yy AS REAL) / mass_per_metre, 2)
    FROM HE WHERE I_yy IS NOT NULL AND mass_per_metre > 0
)
SELECT type, designation, mass_per_metre, I_yy, efficiency_ratio
FROM inertia_ranking 
ORDER BY efficiency_ratio DESC 
LIMIT 20;

-- ============================================================================
-- DIMENSIONAL ANALYSIS
-- ============================================================================

-- Height vs Width ratio analysis for beam optimization
WITH dimensional_analysis AS (
    SELECT 
        'UB' as type, designation, h, b, mass_per_metre,
        CASE 
            WHEN b > 0 THEN ROUND(h / b, 2) 
            ELSE NULL 
        END as h_to_b_ratio,
        CASE 
            WHEN h <= 300 THEN 'Small (≤300mm)'
            WHEN h <= 600 THEN 'Medium (300-600mm)'
            WHEN h <= 900 THEN 'Large (600-900mm)'
            ELSE 'Extra Large (>900mm)'
        END as size_category
    FROM UB WHERE h IS NOT NULL AND b IS NOT NULL AND h > 0 AND b > 0
    UNION ALL
    SELECT 'UC', designation, h, b, mass_per_metre,
           CASE WHEN b > 0 THEN ROUND(h / b, 2) ELSE NULL END,
           CASE 
               WHEN h <= 300 THEN 'Small (≤300mm)'
               WHEN h <= 600 THEN 'Medium (300-600mm)'
               WHEN h <= 900 THEN 'Large (600-900mm)'
               ELSE 'Extra Large (>900mm)'
           END
    FROM UC WHERE h IS NOT NULL AND b IS NOT NULL AND h > 0 AND b > 0
)
SELECT 
    size_category,
    COUNT(*) as section_count,
    ROUND(AVG(h_to_b_ratio), 2) as avg_h_to_b_ratio,
    ROUND(MIN(h_to_b_ratio), 2) as min_ratio,
    ROUND(MAX(h_to_b_ratio), 2) as max_ratio
FROM dimensional_analysis 
WHERE h_to_b_ratio IS NOT NULL
GROUP BY size_category
ORDER BY avg_h_to_b_ratio;

-- ============================================================================
-- HIGH-STRENGTH STEEL ANALYSIS
-- ============================================================================

-- High-strength steel availability by section type
SELECT 
    'UB' as section_type,
    COUNT(*) as total_sections,
    SUM(CASE WHEN histar_fy = 1 THEN 1 ELSE 0 END) as high_strength_count,
    ROUND(100.0 * SUM(CASE WHEN histar_fy = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) as high_strength_percentage
FROM UB
UNION ALL
SELECT 'UC', COUNT(*), 
       SUM(CASE WHEN histar_fy = 1 THEN 1 ELSE 0 END),
       ROUND(100.0 * SUM(CASE WHEN histar_fy = 1 THEN 1 ELSE 0 END) / COUNT(*), 1)
FROM UC
ORDER BY high_strength_percentage DESC;

-- ============================================================================
-- SECTION OPTIMIZATION QUERIES
-- ============================================================================

-- Find optimal sections by loading criteria
-- Example: Sections with high moment capacity per unit weight
WITH optimal_sections AS (
    SELECT 
        'UB' as type, designation, mass_per_metre, I_yy, h,
        ROUND(CAST(I_yy AS REAL) / mass_per_metre, 2) as moment_efficiency,
        ROUND(CAST(I_yy AS REAL) / (h * mass_per_metre), 2) as depth_efficiency
    FROM UB 
    WHERE I_yy IS NOT NULL AND mass_per_metre > 0 AND h > 0
)
SELECT type, designation, mass_per_metre, I_yy, h, moment_efficiency, depth_efficiency
FROM optimal_sections
WHERE moment_efficiency > (SELECT AVG(moment_efficiency) * 1.2 FROM optimal_sections)
ORDER BY moment_efficiency DESC
LIMIT 15;

-- ============================================================================
-- DATA QUALITY AND COMPLETENESS CHECKS
-- ============================================================================

-- Check for missing critical data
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
)
SELECT 
    table_name,
    total_records,
    ROUND(100.0 * has_mass / total_records, 1) as mass_completeness,
    ROUND(100.0 * has_height / total_records, 1) as height_completeness,
    ROUND(100.0 * has_width / total_records, 1) as width_completeness,
    ROUND(100.0 * has_I_yy / total_records, 1) as inertia_completeness
FROM data_completeness
ORDER BY total_records DESC;

-- ============================================================================
-- ADVANCED SEARCH EXAMPLES
-- ============================================================================

-- Parametric section search function
-- Find sections by multiple criteria
WITH parametric_search AS (
    SELECT 
        'UB' as type, designation, mass_per_metre, h, b, I_yy, histar_fy,
        CASE WHEN histar_fy = 1 THEN 'S460' ELSE 'S355' END as steel_grade
    FROM UB 
    WHERE mass_per_metre BETWEEN 100 AND 300  -- Mass range
      AND h BETWEEN 400 AND 600               -- Height range
      AND I_yy > 20000                        -- Minimum moment of inertia
    UNION ALL
    SELECT 'UC', designation, mass_per_metre, h, b, I_yy, histar_fy,
           CASE WHEN histar_fy = 1 THEN 'S460' ELSE 'S355' END
    FROM UC 
    WHERE mass_per_metre BETWEEN 100 AND 300
      AND h BETWEEN 400 AND 600
      AND I_yy > 20000
)
SELECT * FROM parametric_search 
ORDER BY I_yy DESC, mass_per_metre ASC;

-- ============================================================================
-- ENGINEERING CALCULATIONS
-- ============================================================================

-- Section modulus calculations (assuming elastic design)
SELECT 
    designation,
    mass_per_metre,
    h,
    I_yy,
    ROUND(CAST(I_yy AS REAL) * 2.0 / h, 2) as section_modulus_approx,
    CASE 
        WHEN histar_fy = 1 THEN ROUND(CAST(I_yy AS REAL) * 2.0 * 460 / (h * 1000), 2)
        ELSE ROUND(CAST(I_yy AS REAL) * 2.0 * 355 / (h * 1000), 2)
    END as moment_capacity_kNm_approx
FROM UB 
WHERE I_yy IS NOT NULL AND h > 0
ORDER BY moment_capacity_kNm_approx DESC
LIMIT 20;

-- ============================================================================
-- CROSS-DATABASE COMPATIBILITY NOTES
-- ============================================================================

/*
 * SQLite vs PostgreSQL Differences Handled:
 * 
 * 1. String functions: Using standard SQL functions
 * 2. Type casting: Using CAST() instead of :: operator
 * 3. Boolean handling: Using 1/0 for SQLite compatibility
 * 4. Percentile functions: Using ORDER BY + LIMIT/OFFSET for median
 * 5. Schema queries: Separate queries provided for each database
 * 6. Column quoting: Using standard quotes where needed
 * 
 * To use with PostgreSQL:
 * - Uncomment PostgreSQL-specific schema queries
 * - Comment out SQLite-specific .tables command
 * - Replace boolean comparisons if using true/false instead of 1/0
 */
