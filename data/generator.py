"""
Synthetic Loan Application Generator

Generates realistic synthetic loan applications following credit risk patterns
observed in retail banking. The data encodes meaningful correlations between
financial behavior, credit history, and default risk.

Author: Decision Systems Engineering
"""

import uuid
from datetime import datetime, timedelta
from typing import Final
import numpy as np
import pandas as pd

# ============================================================================
# CONSTANTS & CONFIGURATION
# ============================================================================

# Loan purpose categories (fixed set)
LOAN_PURPOSES: Final[tuple[str, ...]] = (
    "debt_consolidation",
    "home_improvement",
    "medical",
    "education",
    "small_business",
    "vehicle",
    "personal",
    "other",
)

# Home ownership categories
HOME_OWNERSHIP: Final[tuple[str, ...]] = ("RENT", "OWN", "MORTGAGE", "OTHER")

# Loan term options (months)
LOAN_TERMS: Final[tuple[int, ...]] = (12, 36, 60)

# Data generation parameters
NUM_APPLICATIONS: Final[int] = 10_000
DATE_RANGE_DAYS: Final[int] = 730  # 24 months
EDGE_CASE_PCT: Final[float] = 0.05  # 5% boundary cases
EXTREME_EDGE_PCT: Final[float] = 0.02  # 2% extreme edge cases
REPEAT_OFFENDER_PCT: Final[float] = 0.08  # 8% repeat offenders

# Random seed for reproducibility
RANDOM_SEED: Final[int] = 42


# ============================================================================
# DATA GENERATOR
# ============================================================================

class LoanApplicationGenerator:
    """
    Generates synthetic loan applications with realistic correlations.

    Key design principles:
    1. Credit score correlates with delinquencies, DTI, income
    2. Income correlates with age, employment, home ownership
    3. Delinquencies cluster (repeat offenders)
    4. Thin files have higher score variance
    """

    def __init__(self, n_applications: int = NUM_APPLICATIONS, random_seed: int = RANDOM_SEED):
        self.n_applications = n_applications
        self.rng = np.random.default_rng(random_seed)
        self.start_date = datetime.now() - timedelta(days=DATE_RANGE_DAYS)

    def generate(self) -> pd.DataFrame:
        """
        Generate complete loan applications dataset.

        Returns:
            pd.DataFrame: Synthetic loan applications
        """
        df = pd.DataFrame(index=range(self.n_applications))

        # Generate in dependency order
        df = self._add_identifiers_and_dates(df)
        df = self._add_demographics(df)
        df = self._add_financial_capacity(df)
        df = self._add_credit_history(df)
        df = self._add_loan_requests(df)
        df = self._add_derived_fields(df)
        df = self._apply_constraints(df)
        df = self._inject_edge_cases(df)

        # Remove derived fields (computed dynamically by engine)
        df = df.drop(columns=['payment_to_income', 'loan_to_income'])

        return df

    # ---------------------------------------------------------------------
    # GENERATION STAGES (in dependency order)
    # ---------------------------------------------------------------------

    def _add_identifiers_and_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add application IDs and dates."""
        df['application_id'] = [str(uuid.uuid4()) for _ in range(self.n_applications)]

        # Random dates within the 24-month window (slightly more recent apps)
        random_days = self.rng.exponential(scale=DATE_RANGE_DAYS / 3, size=self.n_applications)
        random_days = np.clip(random_days, 0, DATE_RANGE_DAYS)
        df['application_date'] = [
            self.start_date + timedelta(days=int(d))
            for d in random_days
        ]

        return df

    def _add_demographics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add age, employment years, home ownership."""
        # Age: normal distribution centered at 38, bounded 21-75
        df['age'] = self.rng.normal(loc=38, scale=12, size=self.n_applications)
        df['age'] = np.clip(df['age'], 21, 75).astype(int)

        # Employment years: correlated with age (soft constraint: <= age - 18)
        max_employment = df['age'] - 18
        df['employment_years'] = self.rng.beta(a=2, b=3, size=self.n_applications) * max_employment
        df['employment_years'] = np.clip(df['employment_years'], 0, max_employment)
        df['employment_years'] = np.round(df['employment_years'], 1)

        # Home ownership: weighted probabilities
        home_probs = [0.45, 0.20, 0.30, 0.05]  # RENT, OWN, MORTGAGE, OTHER
        df['home_ownership'] = self.rng.choice(HOME_OWNERSHIP, size=self.n_applications, p=home_probs)

        return df

    def _add_financial_capacity(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add income and debt_to_income_ratio."""
        # Annual income: log-normal with long right tail
        # Base income influenced by age and employment
        age_factor = 1.0 + 0.005 * (df['age'] - 30)  # Peak around 55
        age_factor = np.clip(age_factor, 0.7, 1.3)

        employment_factor = 1.0 + 0.3 * np.tanh(df['employment_years'] / 10)

        # Home ownership premium
        ownership_income_boost = pd.Series(0.0, index=df.index)
        ownership_income_boost[df['home_ownership'] == 'MORTGAGE'] = 0.15
        ownership_income_boost[df['home_ownership'] == 'OWN'] = 0.10

        # Generate log-normal income
        log_income = np.log(55000) + self.rng.normal(0, 0.6, self.n_applications)
        df['annual_income'] = np.exp(log_income) * age_factor * employment_factor
        df['annual_income'] *= (1 + ownership_income_boost)
        df['annual_income'] = np.clip(df['annual_income'], 15000, 500000)
        df['annual_income'] = np.round(df['annual_income'], 2)

        # Debt to income ratio: right-skewed with spike at 0.0
        # 30% have no debt, rest follow beta distribution
        no_debt_mask = self.rng.random(self.n_applications) < 0.30
        df['debt_to_income_ratio'] = np.zeros(self.n_applications)

        # For those with debt
        has_debt = ~no_debt_mask
        df.loc[has_debt, 'debt_to_income_ratio'] = self.rng.beta(a=2, b=5, size=has_debt.sum()) * 0.55
        df['debt_to_income_ratio'] = np.clip(df['debt_to_income_ratio'], 0.0, 1.0)
        df['debt_to_income_ratio'] = np.round(df['debt_to_income_ratio'], 4)

        return df

    def _add_credit_history(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add credit score, credit history length, delinquencies, public records."""
        # Credit history length: capped at age - 18
        # Adjusted beta distribution to reduce thin-file population to ~10-12%
        max_history = df['age'] - 18
        df['credit_history_length'] = self.rng.beta(a=2.5, b=2.5, size=self.n_applications) * max_history
        df['credit_history_length'] = np.clip(df['credit_history_length'], 0, max_history)
        df['credit_history_length'] = np.round(df['credit_history_length'], 1)

        # Identify thin files (< 2 years) - should be ~10-12% now
        thin_file_mask = df['credit_history_length'] < 2.0

        # Generate base credit score using percentile-based assignment
        # This ensures realistic distribution across credit bands
        # Target: Subprime 18%, Near-prime 22%, Prime 28%, Very Good 18%, Excellent 14%

        # Generate uniform percentiles
        percentiles = self.rng.random(self.n_applications)

        # Assign base scores based on percentile buckets
        # Each band gets a uniform distribution within its range
        base_score = np.zeros(self.n_applications)

        # Subprime (300-579): 18% = 0.00 to 0.18
        mask_subprime = percentiles < 0.18
        base_score[mask_subprime] = 300 + self.rng.random(mask_subprime.sum()) * 279

        # Near-prime (580-659): 22% = 0.18 to 0.40
        mask_nearprime = (percentiles >= 0.18) & (percentiles < 0.40)
        base_score[mask_nearprime] = 580 + self.rng.random(mask_nearprime.sum()) * 79

        # Prime (660-699): 28% = 0.40 to 0.68
        mask_prime = (percentiles >= 0.40) & (percentiles < 0.68)
        base_score[mask_prime] = 660 + self.rng.random(mask_prime.sum()) * 39

        # Very Good (700-749): 18% = 0.68 to 0.86
        mask_vgood = (percentiles >= 0.68) & (percentiles < 0.86)
        base_score[mask_vgood] = 700 + self.rng.random(mask_vgood.sum()) * 49

        # Excellent (750-850): 14% = 0.86 to 1.00
        mask_excellent = percentiles >= 0.86
        base_score[mask_excellent] = 750 + self.rng.random(mask_excellent.sum()) * 100

        # Apply very minimal adjustments - let percentiles drive the distribution
        income_adjustment = 3 * np.tanh((df['annual_income'] - 70000) / 80000)
        history_adjustment = 2 * np.tanh((df['credit_history_length'] - 5) / 20)

        df['credit_score'] = base_score + income_adjustment + history_adjustment

        # Small variance for thin files only
        thin_file_variance = self.rng.normal(0, 30, self.n_applications) * thin_file_mask
        df['credit_score'] += thin_file_variance

        # No credit shocks - the percentile assignment handles distribution

        df['credit_score'] = np.clip(df['credit_score'], 300, 850).astype(int)

        # Generate delinquencies with repeat offender clustering
        repeat_offender_mask = self.rng.random(self.n_applications) < REPEAT_OFFENDER_PCT

        # Base delinquency rate by credit score band
        # Reduced rates to maintain the target distribution
        score_to_delinquency_rate = {
            (300, 579): 0.45,   # Poor
            (580, 659): 0.20,   # Fair
            (660, 699): 0.08,   # Good
            (700, 749): 0.03,   # Very Good
            (750, 850): 0.01,   # Excellent
        }

        base_delinquency_rate = np.zeros(self.n_applications)
        for (low, high), rate in score_to_delinquency_rate.items():
            mask = (df['credit_score'] >= low) & (df['credit_score'] <= high)
            base_delinquency_rate[mask] = rate

        # Boost rate for repeat offenders
        base_delinquency_rate[repeat_offender_mask] *= 4.0

        # Generate 2-year delinquencies
        df['delinquencies_2y'] = self.rng.poisson(
            lam=base_delinquency_rate * 2.8,
            size=self.n_applications
        )
        df['delinquencies_2y'] = np.clip(df['delinquencies_2y'], 0, 15).astype(int)

        # Generate 5-year delinquencies (correlated with 2y)
        historical_multiplier = np.where(
            df['delinquencies_2y'] > 0,
            2.0 + df['delinquencies_2y'] * 0.4,
            1.0
        )
        df['delinquencies_5y'] = df['delinquencies_2y'] + self.rng.poisson(
            lam=base_delinquency_rate * 2.2 * historical_multiplier,
            size=self.n_applications
        )
        df['delinquencies_5y'] = np.clip(df['delinquencies_5y'], df['delinquencies_2y'], 25).astype(int)

        # Apply delinquency penalty to credit score (light penalties to maintain distribution)
        df['credit_score'] -= 25 * df['delinquencies_2y']
        df['credit_score'] -= 12 * (df['delinquencies_5y'] - df['delinquencies_2y'])

        df['credit_score'] = np.clip(df['credit_score'], 300, 850).astype(int)

        # Public records (bankruptcies, liens, judgments)
        # Correlated with delinquencies but rarer
        public_record_rate = 0.015 + 0.04 * (df['delinquencies_5y'] > 0).astype(int)
        df['public_records'] = self.rng.poisson(lam=public_record_rate, size=self.n_applications)
        df['public_records'] = np.clip(df['public_records'], 0, 6).astype(int)

        # Apply public records penalty (additional score reduction)
        df['credit_score'] -= 40 * df['public_records']
        df['credit_score'] = np.clip(df['credit_score'], 300, 850).astype(int)

        return df

    def _add_loan_requests(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add loan amount, purpose, and term."""
        # Loan amount: clustered at round numbers
        # Base amount on income (typically 10-50% of annual income)
        base_loan_ratio = self.rng.beta(a=2, b=3, size=self.n_applications) * 0.6  # 0-60% of income
        df['loan_amount'] = df['annual_income'] * base_loan_ratio

        # Cluster at round numbers ($5k, $10k, $25k, $50k)
        round_numbers = np.array([5000, 10000, 15000, 20000, 25000, 35000, 50000, 75000])
        cluster_prob = 0.60  # 60% get clustered

        for threshold in round_numbers:
            # Pull amounts toward thresholds
            cluster_mask = (self.rng.random(self.n_applications) < (cluster_prob / len(round_numbers)))
            proximity_mask = (df['loan_amount'] > threshold * 0.7) & (df['loan_amount'] < threshold * 1.3)
            target_mask = cluster_mask & proximity_mask
            df.loc[target_mask, 'loan_amount'] = threshold

        df['loan_amount'] = np.clip(df['loan_amount'], 1000, 100000)
        df['loan_amount'] = np.round(df['loan_amount'], 2)

        # Loan purpose: weighted distribution
        purpose_probs = [0.35, 0.15, 0.08, 0.10, 0.08, 0.10, 0.10, 0.04]  # Aligned with LOAN_PURPOSES
        df['loan_purpose'] = self.rng.choice(LOAN_PURPOSES, size=self.n_applications, p=purpose_probs)

        # Loan term: weighted distribution
        term_probs = [0.15, 0.65, 0.20]  # Favor 36-month
        df['loan_term'] = self.rng.choice(LOAN_TERMS, size=self.n_applications, p=term_probs)

        return df

    def _add_derived_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add derived fields for analysis (NOT stored in final table)."""
        # Monthly income
        monthly_income = df['annual_income'] / 12

        # Estimated monthly payment (simple interest approximation)
        annual_rate = 0.10  # Assume 10% APR
        df['payment_to_income'] = (
            (df['loan_amount'] * (1 + annual_rate * df['loan_term'] / 12)) / df['loan_term']
        ) / monthly_income

        # Loan to income ratio
        df['loan_to_income'] = df['loan_amount'] / df['annual_income']

        return df

    def _apply_constraints(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply logical constraints to ensure data consistency."""
        # Ensure employment_years <= age - 18 (fix violations)
        max_employment = df['age'] - 18
        violation_mask = df['employment_years'] > max_employment
        df.loc[violation_mask, 'employment_years'] = max_employment[violation_mask]

        # Ensure credit_history_length <= age - 18
        max_history = df['age'] - 18
        violation_mask = df['credit_history_length'] > max_history
        df.loc[violation_mask, 'credit_history_length'] = max_history[violation_mask]

        return df

    def _inject_edge_cases(self, df: pd.DataFrame) -> pd.DataFrame:
        """Inject boundary and extreme edge cases for testing."""
        n_boundary = int(self.n_applications * EDGE_CASE_PCT)
        n_extreme = int(self.n_applications * EXTREME_EDGE_PCT)

        # Random indices to modify
        boundary_indices = self.rng.choice(self.n_applications, size=n_boundary, replace=False)
        remaining = np.setdiff1d(np.arange(self.n_applications), boundary_indices)
        extreme_indices = self.rng.choice(remaining, size=min(n_extreme, len(remaining)), replace=False)

        # Boundary cases (near policy cutoffs)
        for idx in boundary_indices:
            edge_type = self.rng.integers(0, 4)

            if edge_type == 0:
                # Credit score near 580 (subprime boundary)
                df.loc[idx, 'credit_score'] = self.rng.integers(575, 590)

            elif edge_type == 1:
                # DTI near 0.43 (high leverage boundary)
                df.loc[idx, 'debt_to_income_ratio'] = self.rng.uniform(0.40, 0.46)

            elif edge_type == 2:
                # Payment-to-income near 0.30
                # Adjust loan amount
                monthly_income = df.loc[idx, 'annual_income'] / 12
                target_payment = monthly_income * self.rng.uniform(0.28, 0.32)
                df.loc[idx, 'loan_amount'] = target_payment * df.loc[idx, 'loan_term'] / 1.5  # Approx

            elif edge_type == 3:
                # Credit history near 2 years (thin file boundary)
                df.loc[idx, 'credit_history_length'] = self.rng.uniform(1.8, 2.2)

        # Extreme edge cases
        for idx in extreme_indices:
            edge_type = self.rng.integers(0, 5)

            if edge_type == 0:
                # Very low credit score (but not floor)
                df.loc[idx, 'credit_score'] = self.rng.integers(300, 350)

            elif edge_type == 1:
                # Perfect credit score
                df.loc[idx, 'credit_score'] = self.rng.integers(840, 850)
                df.loc[idx, 'delinquencies_2y'] = 0
                df.loc[idx, 'delinquencies_5y'] = 0

            elif edge_type == 2:
                # Zero debt (very clean)
                df.loc[idx, 'debt_to_income_ratio'] = 0.0
                df.loc[idx, 'credit_score'] = min(df.loc[idx, 'credit_score'] + 30, 850)

            elif edge_type == 3:
                # High DTI (but below hard cap)
                df.loc[idx, 'debt_to_income_ratio'] = self.rng.uniform(0.55, 0.60)

            elif edge_type == 4:
                # New job (employment_years = 0)
                df.loc[idx, 'employment_years'] = 0.0

        # Final clip to ensure all bounds respected
        df['debt_to_income_ratio'] = np.clip(df['debt_to_income_ratio'], 0.0, 0.60)
        df['loan_amount'] = np.clip(df['loan_amount'], 1000, 100000)

        return df


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Generate synthetic data and export to CSV and SQL."""
    print("Generating synthetic loan applications...")
    print(f"  Applications: {NUM_APPLICATIONS:,}")
    print(f"  Date range: {DATE_RANGE_DAYS} days (24 months)")
    print(f"  Random seed: {RANDOM_SEED}")
    print()

    generator = LoanApplicationGenerator(
        n_applications=NUM_APPLICATIONS,
        random_seed=RANDOM_SEED
    )

    df = generator.generate()

    # Reorder columns for readability
    column_order = [
        'application_id', 'application_date',
        'age', 'employment_years', 'home_ownership',
        'annual_income', 'debt_to_income_ratio',
        'credit_score', 'credit_history_length',
        'delinquencies_2y', 'delinquencies_5y', 'public_records',
        'loan_amount', 'loan_purpose', 'loan_term',
    ]

    df = df[column_order]

    # Export to CSV
    output_path = 'data/loan_applications.csv'
    df.to_csv(output_path, index=False)
    print(f"[OK] Data exported to: {output_path}")
    print()

    return df


if __name__ == '__main__':
    main()
