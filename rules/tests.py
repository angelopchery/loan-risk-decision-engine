"""
Policy Rules Layer - Test and Demonstration

This script demonstrates the policy rules layer with example applications
showing various rule triggers.

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from rules import evaluate_policy, validate_application_data, PolicyReasonCode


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


def print_result(test_name: str, validation_result, policy_result):
    """Print test results in a formatted way."""
    print(f"\n{'=' * 80}")
    print(f"TEST: {test_name}")
    print('=' * 80)

    print("\n--- Data Validation ---")
    if validation_result.is_valid:
        print("[PASS] Data validation passed")
    else:
        print(f"[FAIL] Data validation failed")
        for error, code in zip(validation_result.errors, validation_result.error_codes):
            print(f"  - {code}: {error}")

    if not validation_result.is_valid:
        return  # Don't evaluate policy if validation failed

    print("\n--- Policy Evaluation ---")
    print(f"Decision: {policy_result.decision}")
    print(f"Passed: {policy_result.passed}")

    if policy_result.reason_codes:
        print(f"\nTriggered Reason Codes: {[rc.value for rc in policy_result.reason_codes]}")

    if policy_result.blocking_reason:
        print(f"Blocking Reason: {policy_result.blocking_reason.value}")

    if policy_result.refer_reasons:
        print(f"Refer Reasons: {[rr.value for rr in policy_result.refer_reasons]}")


def main():
    """Run test scenarios demonstrating policy rules."""
    print("\n")
    print("*" * 80)
    print("POLICY RULES LAYER - TEST AND DEMONSTRATION")
    print("*" * 80)

    # Test 1: Clean Pass (No rules triggered)
    app1 = create_test_application()
    result1 = validate_application_data(app1)
    policy1 = evaluate_policy(app1)
    print_result("Clean Pass - Eligible Application", result1, policy1)

    # Test 2: Minimum Credit Score Rejection
    app2 = create_test_application(credit_score=480)
    result2 = validate_application_data(app2)
    policy2 = evaluate_policy(app2)
    print_result("PR-001: Minimum Credit Score Rejection", result2, policy2)

    # Test 3: Maximum DTI Rejection
    app3 = create_test_application(debt_to_income_ratio=0.55)
    result3 = validate_application_data(app3)
    policy3 = evaluate_policy(app3)
    print_result("PR-002: Maximum DTI Rejection", result3, policy3)

    # Test 4: Zero Income Rejection
    app4 = create_test_application(annual_income=12000, employment_years=0)
    result4 = validate_application_data(app4)
    policy4 = evaluate_policy(app4)
    print_result("PR-009: Zero Income Rejection", result4, policy4)

    # Test 5: Severe Recent Delinquency (PR-003)
    # This should short-circuit PR-004
    app5 = create_test_application(delinquencies_2y=4, delinquencies_5y=8)
    result5 = validate_application_data(app5)
    policy5 = evaluate_policy(app5)
    print_result("PR-003: Severe Recent Delinquency (short-circuits PR-004)", result5, policy5)

    # Test 6: Severe Historical Delinquency Only (PR-004)
    # PR-003 passes, PR-004 triggers
    app6 = create_test_application(delinquencies_2y=1, delinquencies_5y=7)
    result6 = validate_application_data(app6)
    policy6 = evaluate_policy(app6)
    print_result("PR-004: Severe Historical Delinquency (PR-003 passed)", result6, policy6)

    # Test 7: Public Records Rejection
    app7 = create_test_application(public_records=3)
    result7 = validate_application_data(app7)
    policy7 = evaluate_policy(app7)
    print_result("PR-005: Public Records Rejection", result7, policy7)

    # Test 8: New Employment + High Exposure (REFER)
    app8 = create_test_application(employment_years=0.3, loan_amount=20000)
    result8 = validate_application_data(app8)
    policy8 = evaluate_policy(app8)
    print_result("PR-006: New Employment + High Exposure (REFER)", result8, policy8)

    # Test 9: Unstable Employment Rejection
    app9 = create_test_application(employment_years=0, annual_income=20000)
    result9 = validate_application_data(app9)
    policy9 = evaluate_policy(app9)
    print_result("PR-007: Unstable Employment Rejection", result9, policy9)

    # Test 10: Thin File + High Exposure (REFER)
    app10 = create_test_application(credit_history_length=1.5, loan_amount=30000)
    result10 = validate_application_data(app10)
    policy10 = evaluate_policy(app10)
    print_result("PR-008: Thin File + High Exposure (REFER)", result10, policy10)

    # Test 11: Multiple REFER Reasons
    app11 = create_test_application(
        employment_years=0.3,
        loan_amount=30000,
        credit_history_length=1.5
    )
    result11 = validate_application_data(app11)
    policy11 = evaluate_policy(app11)
    print_result("Multiple REFER Reasons (PR-006 + PR-008)", result11, policy11)

    # Test 12: Data Validation Failure
    app12 = create_test_application(credit_score=900)  # Invalid (out of bounds)
    result12 = validate_application_data(app12)
    print_result("Data Validation Failure (credit_score > 850)", result12, None)

    print("\n")
    print("*" * 80)
    print("TEST SUITE COMPLETE")
    print("*" * 80)
    print("\n")


if __name__ == '__main__':
    main()
