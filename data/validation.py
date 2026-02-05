"""
Data Validation and Summary

Provides validation summaries, distributions, and correlation analysis
for synthetic loan application data.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any


class DataValidator:
    """Validates and summarizes synthetic loan application data."""

    def __init__(self, df: pd.DataFrame):
        self.df = df

    def print_full_summary(self) -> None:
        """Print comprehensive validation summary."""
        print("=" * 80)
        print("SYNTHETIC LOAN APPLICATIONS VALIDATION SUMMARY")
        print("=" * 80)
        print()

        self._print_basic_info()
        self._print_distributions()
        self._print_correlations()
        self._print_edge_case_summary()
        self._print_data_quality_checks()

    def _print_basic_info(self) -> None:
        """Print basic dataset information."""
        print("-" * 80)
        print("BASIC INFORMATION")
        print("-" * 80)
        print(f"Total Applications:     {len(self.df):,}")
        print(f"Date Range:             {self.df['application_date'].min()} to {self.df['application_date'].max()}")
        print(f"Memory Usage:           {self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        print()

    def _print_distributions(self) -> None:
        """Print distribution summaries for key features."""
        print("-" * 80)
        print("DISTRIBUTION SUMMARIES")
        print("-" * 80)

        # Numeric features
        numeric_features = {
            'age': 'Applicant Age',
            'employment_years': 'Employment Years',
            'annual_income': 'Annual Income ($)',
            'debt_to_income_ratio': 'Debt-to-Income Ratio',
            'credit_score': 'Credit Score',
            'credit_history_length': 'Credit History Length (years)',
            'delinquencies_2y': 'Delinquencies (2y)',
            'delinquencies_5y': 'Delinquencies (5y)',
            'public_records': 'Public Records',
            'loan_amount': 'Loan Amount ($)',
        }

        for col, label in numeric_features.items():
            print(f"\n{label}:")
            print(f"  Mean:     {self.df[col].mean():10,.2f}")
            print(f"  Std Dev:  {self.df[col].std():10,.2f}")
            print(f"  Min:      {self.df[col].min():10,.2f}")
            print(f"  25th:     {self.df[col].quantile(0.25):10,.2f}")
            print(f"  Median:   {self.df[col].median():10,.2f}")
            print(f"  75th:     {self.df[col].quantile(0.75):10,.2f}")
            print(f"  Max:      {self.df[col].max():10,.2f}")

        # Categorical features
        print(f"\nHome Ownership:")
        for value, count in self.df['home_ownership'].value_counts().items():
            print(f"  {value:12s}:  {count:5,}  ({count/len(self.df)*100:.1f}%)")

        print(f"\nLoan Purpose:")
        for value, count in self.df['loan_purpose'].value_counts().items():
            print(f"  {value:20s}:  {count:5,}  ({count/len(self.df)*100:.1f}%)")

        print(f"\nLoan Term:")
        for value, count in self.df['loan_term'].value_counts().sort_index().items():
            print(f"  {value:3d} months:  {count:5,}  ({count/len(self.df)*100:.1f}%)")

        # Credit Score Bands (industry standard)
        print(f"\nCredit Score Bands:")
        credit_bands = [
            (300, 579, "Poor (Subprime)"),
            (580, 659, "Fair (Near-prime)"),
            (660, 699, "Good (Prime)"),
            (700, 749, "Very Good (Prime+)"),
            (750, 850, "Excellent (Super-prime)"),
        ]
        for low, high, label in credit_bands:
            count = ((self.df['credit_score'] >= low) & (self.df['credit_score'] <= high)).sum()
            print(f"  {label:25s}:  {count:5,}  ({count/len(self.df)*100:.1f}%)")

        print()

    def _print_correlations(self) -> None:
        """Print key correlations."""
        print("-" * 80)
        print("KEY CORRELATIONS")
        print("-" * 80)

        # Credit score correlations
        print("\nCredit Score Correlations:")
        credit_corr = self.df.corr(numeric_only=True)['credit_score'].sort_values(ascending=False)
        for col, corr in credit_corr.items():
            if col != 'credit_score':
                print(f"  {col:30s}:  {corr:+7.3f}")

        # Income correlations
        print("\nAnnual Income Correlations:")
        income_corr = self.df.corr(numeric_only=True)['annual_income'].sort_values(ascending=False)
        for col, corr in income_corr.items():
            if col != 'annual_income':
                print(f"  {col:30s}:  {corr:+7.3f}")

        # Delinquency correlation
        delinq_corr = self.df[['delinquencies_2y', 'delinquencies_5y']].corr().iloc[0, 1]
        print(f"\nDelinquency Correlation (2y vs 5y): {delinq_corr:+7.3f}")

        print()

    def _print_edge_case_summary(self) -> None:
        """Print edge case counts."""
        print("-" * 80)
        print("EDGE CASE DETECTION")
        print("-" * 80)

        # Policy boundary cases
        credit_score_boundary = ((self.df['credit_score'] >= 575) &
                                 (self.df['credit_score'] <= 590)).sum()
        print(f"\nNear Subprime Boundary (credit_score 575-590):  {credit_score_boundary:5,}")

        dti_boundary = ((self.df['debt_to_income_ratio'] >= 0.40) &
                        (self.df['debt_to_income_ratio'] <= 0.46)).sum()
        print(f"Near DTI Boundary (0.40-0.46):                  {dti_boundary:5,}")

        thin_files = (self.df['credit_history_length'] < 2.0).sum()
        print(f"Thin Credit Files (< 2 years):                   {thin_files:5,}")

        new_employment = (self.df['employment_years'] < 0.5).sum()
        print(f"New Employment (< 0.5 years):                    {new_employment:5,}")

        # Extreme cases
        min_credit = self.df['credit_score'].min()
        max_credit = self.df['credit_score'].max()
        print(f"\nCredit Score Range:                             {min_credit} - {max_credit}")

        zero_debt = (self.df['debt_to_income_ratio'] == 0.0).sum()
        print(f"Zero Debt Applicants:                            {zero_debt:5,}")

        high_dti = (self.df['debt_to_income_ratio'] > 0.50).sum()
        print(f"High DTI (> 0.50):                               {high_dti:5,}")

        repeat_offenders = (self.df['delinquencies_5y'] >= 3).sum()
        print(f"Repeat Offenders (3+ delinquencies in 5y):       {repeat_offenders:5,}")

        perfect_credit = ((self.df['credit_score'] >= 840) &
                          (self.df['delinquencies_2y'] == 0) &
                          (self.df['delinquencies_5y'] == 0)).sum()
        print(f"Perfect Credit (840+, no delinquencies):        {perfect_credit:5,}")

        print()

    def _print_data_quality_checks(self) -> None:
        """Print data quality validation."""
        print("-" * 80)
        print("DATA QUALITY CHECKS")
        print("-" * 80)

        all_passed = True

        # Check for nulls
        nulls = self.df.isnull().sum()
        if nulls.sum() == 0:
            print("\n[OK] No missing values detected")
        else:
            print("\n[FAIL] Missing values found:")
            for col, count in nulls[nulls > 0].items():
                print(f"  {col}: {count}")
            all_passed = False

        # Check employment_years <= age - 18
        employment_violations = (self.df['employment_years'] > (self.df['age'] - 18)).sum()
        if employment_violations == 0:
            print("[OK] All employment_years values respect age constraint")
        else:
            print(f"[FAIL] Employment constraint violations: {employment_violations}")
            all_passed = False

        # Check credit_history_length <= age - 18
        history_violations = (self.df['credit_history_length'] > (self.df['age'] - 18)).sum()
        if history_violations == 0:
            print("[OK] All credit_history_length values respect age constraint")
        else:
            print(f"[FAIL] Credit history constraint violations: {history_violations}")
            all_passed = False

        # Check delinquencies_5y >= delinquencies_2y
        delinq_violations = (self.df['delinquencies_5y'] < self.df['delinquencies_2y']).sum()
        if delinq_violations == 0:
            print("[OK] All delinquency_5y values >= delinquencies_2y")
        else:
            print(f"[FAIL] Delinquency constraint violations: {delinq_violations}")
            all_passed = False

        # Check bounds
        bounds_violations = 0
        if (self.df['age'] < 21).any() or (self.df['age'] > 75).any():
            print("[FAIL] Age bound violations detected")
            bounds_violations += 1
        if (self.df['credit_score'] < 300).any() or (self.df['credit_score'] > 850).any():
            print("[FAIL] Credit score bound violations detected")
            bounds_violations += 1
        if (self.df['debt_to_income_ratio'] < 0).any() or (self.df['debt_to_income_ratio'] > 1).any():
            print("[FAIL] DTI bound violations detected")
            bounds_violations += 1

        if bounds_violations == 0:
            print("[OK] All numeric bounds respected")
        else:
            all_passed = False

        # Check loan_purpose categories
        valid_purposes = {'debt_consolidation', 'home_improvement', 'medical',
                         'education', 'small_business', 'vehicle', 'personal', 'other'}
        invalid_purposes = set(self.df['loan_purpose'].unique()) - valid_purposes
        if len(invalid_purposes) == 0:
            print("[OK] All loan_purpose values are valid")
        else:
            print(f"[FAIL] Invalid loan_purpose values: {invalid_purposes}")
            all_passed = False

        print()
        if all_passed:
            print("[OK] ALL DATA QUALITY CHECKS PASSED")
        else:
            print("[FAIL] SOME DATA QUALITY CHECKS FAILED")
        print()


def main():
    """Load generated data and run validation."""
    try:
        df = pd.read_csv('data/loan_applications.csv')
        validator = DataValidator(df)
        validator.print_full_summary()

        # Also export summary to file
        print("Validation complete.")
        print()

    except FileNotFoundError:
        print("Error: loan_applications.csv not found.")
        print("Run generator.py first to generate the data.")


if __name__ == '__main__':
    main()
