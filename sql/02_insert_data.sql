-- ============================================================================
-- Credit Risk Decision Engine - Data Import Script
-- ============================================================================
-- This script imports the synthetic loan applications from CSV.
-- Run this after running the Python data generator.
--
-- Usage:
--   psql -U your_user -d your_database -f sql/02_insert_data.sql
--
-- Note: Update the file path below if your CSV is in a different location.
-- ============================================================================

-- Set the path to your CSV file (adjust as needed)
\echo 'Importing loan applications from CSV...'

-- Import data from CSV
-- Note: This requires the CSV file to be accessible to the PostgreSQL server.
-- For local development with file access:
COPY loan_applications (
    application_id,
    application_date,
    age,
    employment_years,
    home_ownership,
    annual_income,
    debt_to_income_ratio,
    credit_score,
    credit_history_length,
    delinquencies_2y,
    delinquencies_5y,
    public_records,
    loan_amount,
    loan_purpose,
    loan_term
) FROM '/data/loan_applications.csv'
DELIMITER ','
CSV HEADER;

-- Display summary
\echo ''
\echo '============================================================================'
SELECT
    'Import complete' as status,
    COUNT(*) as total_applications,
    MIN(application_date) as earliest_application,
    MAX(application_date) as latest_application
FROM loan_applications;
\echo '============================================================================'

-- Display distribution summary
\echo ''
\echo 'Credit Score Distribution:'
SELECT
    CASE
        WHEN credit_score < 580 THEN 'Poor (300-579)'
        WHEN credit_score < 660 THEN 'Fair (580-659)'
        WHEN credit_score < 700 THEN 'Good (660-699)'
        WHEN credit_score < 750 THEN 'Very Good (700-749)'
        ELSE 'Excellent (750-850)'
    END as credit_band,
    COUNT(*) as count,
    ROUND(COUNT(*)::NUMERIC / (SELECT COUNT(*) FROM loan_applications) * 100, 1) as percentage
FROM loan_applications
GROUP BY
    CASE
        WHEN credit_score < 580 THEN 'Poor (300-579)'
        WHEN credit_score < 660 THEN 'Fair (580-659)'
        WHEN credit_score < 700 THEN 'Good (660-699)'
        WHEN credit_score < 750 THEN 'Very Good (700-749)'
        ELSE 'Excellent (750-850)'
    END
ORDER BY MIN(credit_score);

\echo ''
\echo 'Loan Purpose Distribution:'
SELECT
    loan_purpose,
    COUNT(*) as count,
    ROUND(COUNT(*)::NUMERIC / (SELECT COUNT(*) FROM loan_applications) * 100, 1) as percentage
FROM loan_applications
GROUP BY loan_purpose
ORDER BY COUNT(*) DESC;

\echo ''
\echo '============================================================================'
\echo 'Data import completed successfully'
\echo '============================================================================'
