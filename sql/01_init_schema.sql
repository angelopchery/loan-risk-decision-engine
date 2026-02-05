-- ============================================================================
-- Credit Risk Decision Engine - Database Schema Initialization
-- ============================================================================
-- This script creates the database schema for the credit risk decision engine.
--
-- Tables:
--   loan_applications: Stores synthetic loan application data
--   decision_log: Stores decision history for audit and analysis
--
-- Author: Decision Systems Engineering
-- ============================================================================

-- Enable UUID extension (if not already enabled)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- TABLE: loan_applications
-- ============================================================================
-- Core table storing loan application data used for decisioning.
-- All constraints are enforced at the database level for data integrity.

CREATE TABLE IF NOT EXISTS loan_applications (
    -- Primary Key
    application_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    application_date TIMESTAMP NOT NULL,

    -- Demographics
    age INTEGER NOT NULL CHECK (age >= 21 AND age <= 75),
    employment_years FLOAT NOT NULL CHECK (employment_years >= 0),
    home_ownership VARCHAR(20) NOT NULL CHECK (home_ownership IN ('RENT', 'OWN', 'MORTGAGE', 'OTHER')),

    -- Financial Capacity
    annual_income FLOAT NOT NULL CHECK (annual_income >= 15000),
    debt_to_income_ratio FLOAT NOT NULL CHECK (debt_to_income_ratio >= 0 AND debt_to_income_ratio <= 1),

    -- Credit History
    credit_score INTEGER NOT NULL CHECK (credit_score >= 300 AND credit_score <= 850),
    credit_history_length FLOAT NOT NULL CHECK (credit_history_length >= 0),
    delinquencies_2y INTEGER NOT NULL CHECK (delinquencies_2y >= 0),
    delinquencies_5y INTEGER NOT NULL CHECK (delinquencies_5y >= 0),
    public_records INTEGER NOT NULL CHECK (public_records >= 0),

    -- Loan Request
    loan_amount FLOAT NOT NULL CHECK (loan_amount >= 1000 AND loan_amount <= 100000),
    loan_purpose VARCHAR(50) NOT NULL,
    loan_term INTEGER NOT NULL CHECK (loan_term IN (12, 36, 60)),

    -- Audit Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- TABLE: decision_log
-- ============================================================================
-- Decision logging table for audit, governance, and analysis.
-- Stores the complete decision context for each application.

CREATE TABLE IF NOT EXISTS decision_log (
    -- Primary Key
    log_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    -- Reference to Application
    application_id UUID NOT NULL REFERENCES loan_applications(application_id),

    -- Decision Timestamp
    decision_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Decision Output (from Decision Engine)
    decision VARCHAR(20) NOT NULL CHECK (decision IN ('APPROVE', 'REFER', 'REJECT', 'ESCALATE')),
    risk_score FLOAT NOT NULL CHECK (risk_score >= 0 AND risk_score <= 1),
    risk_band VARCHAR(20) NOT NULL,
    exposure_band VARCHAR(10) NOT NULL,

    -- Decision Confidence
    -- NOTE: This is a relative confidence score (0.0 to 1.0), not a probability.
    -- Values closer to 1.0 indicate the decision is far from threshold boundaries.
    -- Values closer to 0.5 indicate the decision is near a threshold (higher uncertainty).
    decision_confidence FLOAT NOT NULL CHECK (decision_confidence >= 0 AND decision_confidence <= 1),

    -- Reason Codes
    -- Stored as JSONB array of strings for structured querying
    -- Example: ["POLICY_MIN_CREDIT_SCORE", "HIGH_DELINQUENCY_HISTORY"]
    reason_codes JSONB NOT NULL,

    -- Strategy Version
    strategy_version VARCHAR(20) NOT NULL,

    -- Audit Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES
-- ============================================================================
-- Create indexes to support common query patterns

-- loan_applications indexes
CREATE INDEX IF NOT EXISTS idx_loan_applications_credit_score
    ON loan_applications(credit_score);

CREATE INDEX IF NOT EXISTS idx_loan_applications_application_date
    ON loan_applications(application_date);

CREATE INDEX IF NOT EXISTS idx_loan_applications_loan_amount
    ON loan_applications(loan_amount);

CREATE INDEX IF NOT EXISTS idx_loan_applications_loan_purpose
    ON loan_applications(loan_purpose);

-- decision_log indexes
CREATE INDEX IF NOT EXISTS idx_decision_log_application_id
    ON decision_log(application_id);

CREATE INDEX IF NOT EXISTS idx_decision_log_decision
    ON decision_log(decision);

CREATE INDEX IF NOT EXISTS idx_decision_log_timestamp
    ON decision_log(decision_timestamp);

CREATE INDEX IF NOT EXISTS idx_decision_log_risk_band
    ON decision_log(risk_band);

-- GIN index for reason_codes JSONB array queries
CREATE INDEX IF NOT EXISTS idx_decision_log_reason_codes
    ON decision_log USING GIN (reason_codes);

-- ============================================================================
-- TRIGGERS
-- ============================================================================
-- Auto-update updated_at timestamp

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_loan_applications_updated_at
    BEFORE UPDATE ON loan_applications
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- VIEWS (Optional - for analytics)
-- ============================================================================

-- Decision summary view
CREATE OR REPLACE VIEW decision_summary AS
SELECT
    dl.decision,
    COUNT(*) as application_count,
    AVG(dl.risk_score) as avg_risk_score,
    AVG(dl.decision_confidence) as avg_confidence,
    COUNT(*) FILTER (WHERE dl.decision = 'APPROVE')::FLOAT / COUNT(*) * 100 as approval_rate_pct
FROM decision_log dl
GROUP BY dl.decision;

-- ============================================================================
-- GRANTS (adjust for your environment)
-- ============================================================================
-- Uncomment and modify based on your security requirements
-- GRANT SELECT, INSERT, UPDATE ON loan_applications TO your_app_user;
-- GRANT SELECT, INSERT ON decision_log TO your_app_user;

-- ============================================================================
-- COMPLETION MESSAGE
-- ============================================================================
DO $$
BEGIN
    RAISE NOTICE '============================================================================';
    RAISE NOTICE 'Database schema initialized successfully';
    RAISE NOTICE 'Tables created: loan_applications, decision_log';
    RAISE NOTICE 'Indexes created for common query patterns';
    RAISE NOTICE 'Triggers created for auto-updating timestamps';
    RAISE NOTICE '============================================================================';
END $$;
