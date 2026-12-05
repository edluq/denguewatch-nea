-- =============================================
-- DENGUEWATCH NEA
-- Database initialization
-- =============================================

-- Enable geospatial capabilities
CREATE EXTENSION IF NOT EXISTS postgis;

-- Create Medallion Architecture schemas
CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

-- Create audit schema
CREATE SCHEMA IF NOT EXISTS audit;

-- Schema documentation
COMMENT ON SCHEMA bronze IS
    'Original data from external sources';

COMMENT ON SCHEMA silver IS
    'Cleaned, normalized and validated data';

COMMENT ON SCHEMA gold IS
    'Analytical models and business indicators';

COMMENT ON SCHEMA audit IS
    'Pipeline execution and data quality auditing';
