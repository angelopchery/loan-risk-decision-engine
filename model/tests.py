"""
Risk Scoring Model - Test and Demonstration

This script demonstrates the trained risk scoring model with example applications.

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from model import load_model, predict_pd
from rules import evaluate_policy


def create_test_application(**overrides):
    """Create a base application with optional overrides."""
    application = {
        'application_id': 'test-001',
        'application_date': '2024-02-01T00:00:00',
        'age': 38,
        'employment_years': 5.0,
        'home_ownership': 'MORTGAGE',
        'annual_income': 75000,
        'debt_to_income_ratio': 0.30,
        'credit_score': 700,
        'credit_history_length': 8.0,
        'delinquencies_2y': 0,
        'delinquencies_5y': 0,
        'public_records': 0,
        'loan_amount': 15000,
        'loan_purpose': 'debt_consolidation',
        'loan_term': 36,
    }
    application.update(overrides)
    return application


def main():
    """Run test scenarios demonstrating PD prediction."""
    print("\n")
    print("*" * 80)
    print("RISK SCORING MODEL - TEST AND DEMONSTRATION")
    print("*" * 80)

    # Load trained model
    print("\nLoading trained model...")
    model = load_model()
    print(f"Model version: {model.version}")
    print(f"Features: {len(model.feature_names)}")

    # Test applications
    test_cases = [
        {
            'name': 'Low Risk (Excellent Profile)',
            'app': create_test_application(
                credit_score=780,
                debt_to_income_ratio=0.20,
                delinquencies_2y=0,
                annual_income=120000,
                employment_years=15,
            )
        },
        {
            'name': 'Medium Risk (Prime Profile)',
            'app': create_test_application(
                credit_score=680,
                debt_to_income_ratio=0.35,
                delinquencies_2y=0,
                annual_income=65000,
                employment_years=5,
            )
        },
        {
            'name': 'High Risk (Near-Prime with Issues)',
            'app': create_test_application(
                credit_score=620,
                debt_to_income_ratio=0.42,
                delinquencies_2y=1,
                annual_income=45000,
                employment_years=2,
            )
        },
        {
            'name': 'Very High Risk (Subprime Characteristics)',
            'app': create_test_application(
                credit_score=560,
                debt_to_income_ratio=0.48,
                delinquencies_2y=2,
                annual_income=30000,
                employment_years=1,
            )
        },
        {
            'name': 'Edge Case: High Income, High Exposure',
            'app': create_test_application(
                credit_score=720,
                debt_to_income_ratio=0.38,
                delinquencies_2y=0,
                annual_income=200000,
                loan_amount=80000,  # High exposure
            )
        },
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 80}")
        print(f"TEST CASE {i}: {test_case['name']}")
        print('=' * 80)

        app = test_case['app']

        # Show key features
        print("\nKey Features:")
        print(f"  Credit Score:         {app['credit_score']}")
        print(f"  DTI:                  {app['debt_to_income_ratio']:.2f}")
        print(f"  Delinquencies (2y):    {app['delinquencies_2y']}")
        print(f"  Employment Years:     {app['employment_years']}")
        print(f"  Annual Income:        ${app['annual_income']:,.0f}")
        print(f"  Loan Amount:          ${app['loan_amount']:,.0f}")

        # Check policy (model only trained on policy-passing applications)
        policy_result = evaluate_policy(app)
        print(f"\nPolicy Check:")
        print(f"  Decision: {policy_result.decision}")
        print(f"  Passed: {policy_result.passed}")

        if not policy_result.passed:
            print(f"  Reason: {policy_result.blocking_reason.value}")
            print("  Application would NOT reach scoring model (policy rejection)")
            continue

        # Predict PD
        pd = predict_pd(app, model)
        print(f"\nRisk Score:")
        print(f"  Probability of Default: {pd:.4f} ({pd*100:.2f}%)")
        print(f"  Confidence (1-PD):     {1-pd:.4f} ({(1-pd)*100:.2f}%)")

        # Risk band interpretation
        if pd < 0.02:
            risk_band = "VERY_LOW"
        elif pd < 0.05:
            risk_band = "LOW"
        elif pd < 0.10:
            risk_band = "MEDIUM"
        elif pd < 0.20:
            risk_band = "HIGH"
        else:
            risk_band = "VERY_HIGH"

        print(f"  Risk Band:            {risk_band}")

    # Show model coefficients for explainability
    print(f"\n{'=' * 80}")
    print("MODEL COEFFICIENTS (Explainability)")
    print('=' * 80)
    print("\nFeature                          Coefficient    Interpretation")
    print("-" * 80)

    coeffs = model.get_coefficients()
    intercept = model.get_intercept()

    feature_display = {
        'credit_score': 'Credit Score',
        'debt_to_income_ratio': 'DTI',
        'delinquencies_2y': 'Delinquencies (2y)',
        'credit_history_length': 'Credit History',
        'employment_years': 'Employment Years',
        'log_annual_income': 'Log(Income)',
        'loan_to_income_ratio': 'Loan-to-Income',
    }

    for feature, coef in coeffs.items():
        display_name = feature_display.get(feature, feature)
        if coef < 0:
            interpretation = "(neg) Lower PD"
        else:
            interpretation = "(pos) Higher PD"
        print(f"  {display_name:30s}  {coef:+8.4f}      {interpretation}")

    print(f"  {'Intercept':30s}  {intercept:+8.4f}")

    print("\n")
    print("*" * 80)
    print("TEST SUITE COMPLETE")
    print("*" * 80)
    print("\n")


if __name__ == '__main__':
    main()
