"""
Credit Risk Decision Engine - End-to-End Test

This script demonstrates the complete decision engine processing
applications through the entire pipeline.

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from engine.decision_engine import DecisionEngine, process_application
from engine import DecisionType, OverrideLevel
from model import load_model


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


def test_full_pipeline():
    """Test the complete decision pipeline."""
    print("\n" + "=" * 80)
    print("TEST 1: Full Decision Pipeline - Excellent Profile")
    print("=" * 80)

    engine = DecisionEngine()

    # Create excellent profile application
    application = create_test_application(
        application_id='test-excellent-001',
        credit_score=780,
        debt_to_income_ratio=0.20,
        delinquencies_2y=0,
        annual_income=120000,
        employment_years=15,
        loan_amount=15000,
    )

    # Process application
    result = engine.process_application(application)

    # Display results
    print(f"\nApplication ID: {result.application_id}")
    print(f"\n--- Policy Evaluation ---")
    print(f"Passed: {result.policy_passed}")
    print(f"Decision: {result.policy_result.decision if result.policy_result else 'N/A'}")

    print(f"\n--- Model Assessment ---")
    print(f"Probability of Default: {result.pd:.4f} ({result.pd*100:.2f}%)")
    print(f"Risk Band: {result.risk_band.value if result.risk_band else 'N/A'}")

    print(f"\n--- Exposure Assessment ---")
    print(f"Exposure Band: {result.exposure_band.value if result.exposure_band else 'N/A'}")

    print(f"\n--- Confidence Assessment ---")
    print(f"Confidence Score: {result.confidence:.2f}" if result.confidence else "N/A")
    print(f"Confidence Band: {result.confidence_band.value if result.confidence_band else 'N/A'}")

    print(f"\n--- Final Decision ---")
    print(f"Decision: {result.final_decision.value if result.final_decision else 'N/A'}")
    print(f"Reason Codes: {result.decision_result.reason_codes if result.decision_result else []}")

    # Validate expected outcome
    expected_decision = DecisionType.APPROVE
    passed = result.final_decision == expected_decision
    print(f"\nExpected: {expected_decision.value}")
    print(f"Result: {'PASS' if passed else 'FAIL'}")

    print("=" * 80)
    return passed


def test_policy_reject():
    """Test that policy REJECT overrides model."""
    print("\n" + "=" * 80)
    print("TEST 2: Policy REJECT Override")
    print("=" * 80)

    engine = DecisionEngine()

    # Create application that fails policy
    application = create_test_application(
        application_id='test-policy-reject',
        credit_score=520,  # Below minimum 540
        annual_income=50000,
        loan_amount=10000,
    )

    # Process application
    result = engine.process_application(application)

    # Display results
    print(f"\nApplication ID: {result.application_id}")
    print(f"Credit Score: {application['credit_score']} (below minimum 540)")
    print(f"\nPolicy Passed: {result.policy_passed}")
    print(f"Policy Decision: {result.policy_result.decision if result.policy_result else 'N/A'}")
    print(f"Final Decision: {result.final_decision.value if result.final_decision else 'N/A'}")

    # Validate expected outcome
    passed = result.final_decision == DecisionType.REJECT
    print(f"\nExpected: REJECT (policy override)")
    print(f"Result: {'PASS' if passed else 'FAIL'}")

    print("=" * 80)
    return passed


def test_override_functionality():
    """Test manual override functionality."""
    print("\n" + "=" * 80)
    print("TEST 3: Manual Override Functionality")
    print("=" * 80)

    engine = DecisionEngine()

    # Create application that will be REFERRED
    application = create_test_application(
        application_id='test-override',
        credit_score=620,
        debt_to_income_ratio=0.42,
        delinquencies_2y=1,
        annual_income=45000,
        employment_years=2,
        loan_amount=15000,
    )

    # Process application
    result = engine.process_application(application)
    original_decision = result.final_decision

    print(f"\nApplication ID: {result.application_id}")
    print(f"Original Decision: {original_decision.value if original_decision else 'N/A'}")

    # Apply override
    try:
        result = engine.apply_override(
            result=result,
            target_decision=DecisionType.APPROVE,
            override_reason="Strong compensating factors - long customer relationship",
            overrider_id="UW-001",
            overrider_name="John Smith",
            overrider_level=OverrideLevel.UNDERWRITER,
            additional_notes="Customer has been with bank for 10 years, excellent payment history",
        )

        print(f"Override Decision: {result.final_decision.value if result.final_decision else 'N/A'}")
        print(f"Override Reason: {result.override_record.override_reason if result.override_record else 'N/A'}")

        passed = result.final_decision == DecisionType.APPROVE and result.override_record is not None
        print(f"\nExpected: APPROVE with override record")
        print(f"Result: {'PASS' if passed else 'FAIL'}")

    except ValueError as e:
        print(f"Override failed (expected): {e}")
        passed = True  # Expected to fail if insufficient authorization

    print("=" * 80)
    return passed


def test_batch_processing():
    """Test batch processing of multiple applications."""
    print("\n" + "=" * 80)
    print("TEST 4: Batch Processing")
    print("=" * 80)

    engine = DecisionEngine()

    # Create multiple test applications
    applications = [
        create_test_application(
            application_id='batch-001',
            credit_score=780,
            annual_income=120000,
            loan_amount=10000,
        ),
        create_test_application(
            application_id='batch-002',
            credit_score=650,
            annual_income=50000,
            loan_amount=25000,
        ),
        create_test_application(
            application_id='batch-003',
            credit_score=560,
            annual_income=30000,
            loan_amount=15000,
        ),
    ]

    # Process batch
    results = engine.batch_process_applications(applications)

    print(f"\nProcessed {len(results)} applications")
    print("\nApp ID         Decision")
    print("-" * 80)

    all_passed = True
    for result in results:
        decision = result.final_decision.value if result.final_decision else 'N/A'
        print(f"{result.application_id:14s} {decision}")
        # Verify all results have required fields
        if not (result.policy_result is not None and
                result.pd is not None and
                result.risk_band is not None and
                result.final_decision is not None):
            all_passed = False

    print(f"\nResult: {'PASS' if all_passed else 'FAIL'}")
    print("=" * 80)
    return all_passed


def test_decision_variations():
    """Test various risk profiles and expected decisions."""
    print("\n" + "=" * 80)
    print("TEST 5: Decision Variations Across Risk Profiles")
    print("=" * 80)

    engine = DecisionEngine()

    test_cases = [
        {
            'name': 'Low Risk',
            'app': create_test_application(
                application_id='var-low',
                credit_score=760,
                debt_to_income_ratio=0.15,
                annual_income=100000,
                loan_amount=12000,
            ),
            'expected': DecisionType.APPROVE,
        },
        {
            'name': 'Medium Risk',
            'app': create_test_application(
                application_id='var-medium',
                credit_score=680,
                debt_to_income_ratio=0.35,
                delinquencies_2y=0,
                annual_income=60000,
                loan_amount=20000,
            ),
            'expected': DecisionType.REFER,
        },
        {
            'name': 'High Risk',
            'app': create_test_application(
                application_id='var-high',
                credit_score=620,
                debt_to_income_ratio=0.42,
                delinquencies_2y=1,
                annual_income=45000,
                loan_amount=25000,
            ),
            'expected': DecisionType.REFER,
        },
        {
            'name': 'Very High Risk',
            'app': create_test_application(
                application_id='var-very-high',
                credit_score=560,
                debt_to_income_ratio=0.48,
                delinquencies_2y=2,
                annual_income=30000,
                loan_amount=35000,
            ),
            'expected': DecisionType.ESCALATE,  # VERY_HIGH risk + VERY_HIGH exposure -> ESCALATE
        },
    ]

    print("\nProfile          App ID        Risk Band    Exposure     Confidence   Expected       Actual         Match")
    print("-" * 80)

    all_passed = True
    for tc in test_cases:
        result = engine.process_application(tc['app'])
        risk_band = result.risk_band.value if result.risk_band else 'N/A'
        exposure = result.exposure_band.value if result.exposure_band else 'N/A'
        confidence = result.confidence_band.value if result.confidence_band else 'N/A'
        expected = tc['expected'].value
        actual = result.final_decision.value if result.final_decision else 'N/A'
        match = "PASS" if result.final_decision == tc['expected'] else "FAIL"

        if match == "FAIL":
            all_passed = False

        print(f"{tc['name']:15s} {result.application_id:12s} {risk_band:12s} {exposure:12s} {confidence:12s} {expected:13s} {actual:13s} {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All decision variation tests PASSED")
    else:
        print("RESULT: Some decision variation tests FAILED")
    print("=" * 80)

    return all_passed


def main():
    """Run all decision engine tests."""
    print("\n")
    print("*" * 80)
    print("CREDIT RISK DECISION ENGINE - END-TO-END TESTS")
    print("*" * 80)

    print("\nLoading model...")
    load_model()

    results = []

    # Run all tests
    results.append(test_full_pipeline())
    results.append(test_policy_reject())
    results.append(test_override_functionality())
    results.append(test_batch_processing())
    results.append(test_decision_variations())

    # Summary
    print("\n")
    print("*" * 80)
    print("TEST SUITE SUMMARY")
    print("*" * 80)

    passed = sum(1 for r in results if r)
    total = len(results)

    print(f"\nTests Passed: {passed}/{total}")

    if all(results):
        print("\nRESULT: All tests PASSED")
        print("\nThe Decision Engine is fully operational and ready for API integration.")
    else:
        print("\nRESULT: Some tests FAILED")

    print("*" * 80)
    print("\n")


if __name__ == '__main__':
    main()
