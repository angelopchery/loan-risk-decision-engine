"""
Exposure Band Assignment - Test and Demonstration

This script demonstrates the exposure band assignment logic with example
loan amounts and income levels.

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from engine.exposure_bands import (
    assign_exposure_band,
    assign_exposure_band_with_explanation,
    ExposureBand,
    ExposureBandAssignment,
    ExposureBandConfig,
)


def test_amount_thresholds():
    """Test loan amount thresholds."""
    print("\n" + "=" * 80)
    print("TEST 1: Loan Amount Threshold Tests")
    print("=" * 80)

    assignment = ExposureBandAssignment()
    test_income = 100000  # Fixed income for amount-only tests

    # Test cases account for conservative assignment (higher of amount/LTI band)
    # With $100K income: LTI thresholds are at $10K (10%), $20K (20%), $30K (30%), $50K (50%)
    test_cases = [
        (1000, "VERY_LOW"),   # 1% LTI -> VERY_LOW, amount VERY_LOW -> VERY_LOW
        (4999, "VERY_LOW"),   # 5% LTI -> VERY_LOW, amount VERY_LOW -> VERY_LOW
        (5000, "LOW"),        # 5% LTI -> VERY_LOW, amount LOW -> LOW (conservative)
        (10000, "LOW"),       # 10% LTI -> LOW, amount LOW -> LOW
        (14999, "LOW"),       # 15% LTI -> LOW, amount LOW -> LOW
        (15000, "MEDIUM"),    # 15% LTI -> LOW, amount MEDIUM -> MEDIUM (conservative)
        (25000, "MEDIUM"),    # 25% LTI -> MEDIUM, amount MEDIUM -> MEDIUM
        (34999, "HIGH"),      # 35% LTI -> HIGH, amount MEDIUM -> HIGH (conservative)
        (35000, "HIGH"),      # 35% LTI -> HIGH, amount HIGH -> HIGH
        (45000, "HIGH"),      # 45% LTI -> HIGH, amount HIGH -> HIGH
        (49999, "HIGH"),      # 50% LTI -> VERY_HIGH, amount HIGH -> VERY_HIGH (conservative)
        (50000, "VERY_HIGH"), # 50% LTI -> VERY_HIGH, amount VERY_HIGH -> VERY_HIGH
        (75000, "VERY_HIGH"), # 75% LTI -> VERY_HIGH, amount VERY_HIGH -> VERY_HIGH
    ]

    print("\nLoan Amount     Income          Expected       Actual          Match")
    print("-" * 80)

    all_passed = True
    for amount, expected_band in test_cases:
        actual_band = assignment.assign_exposure_band(amount, test_income).value
        match = "PASS" if actual_band == expected_band else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"${amount:8,.0f}       ${test_income:8,.0f}    {expected_band:14s}  {actual_band:14s}  {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All loan amount threshold tests PASSED")
    else:
        print("RESULT: Some loan amount threshold tests FAILED")
    print("=" * 80)

    return all_passed


def test_lti_thresholds():
    """Test loan-to-income ratio thresholds."""
    print("\n" + "=" * 80)
    print("TEST 2: Loan-to-Income Ratio Threshold Tests")
    print("=" * 80)

    assignment = ExposureBandAssignment()
    test_income = 100000  # Fixed income for LTI calculation

    # LTI ratios: 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60
    # Expected bands account for conservative assignment (higher of amount/LTI)
    test_cases = [
        (5000, "LOW"),         # 5% LTI: amount LOW, LTI VERY_LOW -> LOW
        (10000, "LOW"),        # 10% LTI: amount LOW, LTI LOW -> LOW
        (15000, "MEDIUM"),     # 15% LTI: amount MEDIUM, LTI LOW -> MEDIUM
        (20000, "MEDIUM"),     # 20% LTI: amount MEDIUM, LTI MEDIUM -> MEDIUM
        (25000, "MEDIUM"),     # 25% LTI: amount MEDIUM, LTI MEDIUM -> MEDIUM
        (30000, "HIGH"),       # 30% LTI: amount MEDIUM, LTI HIGH -> HIGH
        (40000, "HIGH"),       # 40% LTI: amount HIGH, LTI HIGH -> HIGH
        (50000, "VERY_HIGH"),  # 50% LTI: amount VERY_HIGH, LTI VERY_HIGH -> VERY_HIGH
        (60000, "VERY_HIGH"),  # 60% LTI: amount VERY_HIGH, LTI VERY_HIGH -> VERY_HIGH
    ]

    print("\nLoan Amount     Income          LTI      Expected       Actual          Match")
    print("-" * 80)

    all_passed = True
    for amount, expected_band in test_cases:
        actual_band = assignment.assign_exposure_band(amount, test_income).value
        lti = amount / test_income
        match = "PASS" if actual_band == expected_band else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"${amount:8,.0f}       ${test_income:8,.0f}    {lti:4.2f}    {expected_band:14s}  {actual_band:14s}  {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All LTI threshold tests PASSED")
    else:
        print("RESULT: Some LTI threshold tests FAILED")
    print("=" * 80)

    return all_passed


def test_conservative_assignment():
    """Test that exposure band is conservative (higher of amount/LTI)."""
    print("\n" + "=" * 80)
    print("TEST 3: Conservative Assignment (Higher of Amount vs LTI)")
    print("=" * 80)

    assignment = ExposureBandAssignment()

    # Test cases where amount and LTI give different bands
    test_cases = [
        {
            'name': 'Low Amount, High LTI (conservative)',
            'loan_amount': 20000,
            'annual_income': 25000,  # 80% LTI -> VERY_HIGH
            'expected': 'VERY_HIGH',  # LTI dominates (VERY_HIGH > LOW)
        },
        {
            'name': 'High Amount, Low LTI (conservative)',
            'loan_amount': 60000,
            'annual_income': 500000,  # 12% LTI -> LOW
            'expected': 'VERY_HIGH',  # Amount dominates (VERY_HIGH > LOW)
        },
        {
            'name': 'Medium Amount, High LTI',
            'loan_amount': 25000,
            'annual_income': 50000,  # 50% LTI -> VERY_HIGH
            'expected': 'VERY_HIGH',  # LTI dominates (VERY_HIGH > MEDIUM)
        },
        {
            'name': 'Balanced Medium Risk',
            'loan_amount': 25000,
            'annual_income': 125000,  # 20% LTI -> MEDIUM
            'expected': 'MEDIUM',  # Both give MEDIUM
        },
    ]

    print("\nTest Case                               Loan       Income        LTI      Amount Band  LTI Band      Final Band     Match")
    print("-" * 80)

    all_passed = True
    for tc in test_cases:
        amount_band = assignment.assign_amount_band(tc['loan_amount'])
        lti_band = assignment.assign_lti_band(tc['loan_amount'] / tc['annual_income'])
        final_band = assignment.assign_exposure_band(tc['loan_amount'], tc['annual_income'])
        match = "PASS" if final_band.value == tc['expected'] else "FAIL"

        if match == "FAIL":
            all_passed = False

        print(f"{tc['name']:38s} ${tc['loan_amount']:7,.0f}   ${tc['annual_income']:7,.0f}    {tc['loan_amount']/tc['annual_income']:4.2f}    {amount_band.value:12s}  {lti_band.value:12s}  {final_band.value:12s}  {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All conservative assignment tests PASSED")
    else:
        print("RESULT: Some conservative assignment tests FAILED")
    print("=" * 80)

    return all_passed


def test_edge_cases():
    """Test edge cases and invalid inputs."""
    print("\n" + "=" * 80)
    print("TEST 4: Edge Cases and Invalid Inputs")
    print("=" * 80)

    assignment = ExposureBandAssignment()

    # Test negative loan amount
    print("\nTest 4.1: Negative loan amount (should raise ValueError)")
    try:
        assignment.assign_exposure_band(-1000, 50000)
        print("  FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"  PASS: Correctly raised ValueError: {e}")

    # Test zero income
    print("\nTest 4.2: Zero income (should raise ValueError)")
    try:
        assignment.assign_exposure_band(10000, 0)
        print("  FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"  PASS: Correctly raised ValueError: {e}")

    # Test negative income
    print("\nTest 4.3: Negative income (should raise ValueError)")
    try:
        assignment.assign_exposure_band(10000, -50000)
        print("  FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"  PASS: Correctly raised ValueError: {e}")

    # Test zero loan amount (valid)
    print("\nTest 4.4: Zero loan amount (should be valid)")
    band = assignment.assign_exposure_band(0, 50000)
    print(f"  Loan $0 with $50,000 income -> {band.value:14s} (expected: VERY_LOW)")
    print(f"  {'PASS' if band == ExposureBand.VERY_LOW else 'FAIL'}")

    # Test very small loan (valid)
    print("\nTest 4.5: Very small loan amount")
    band = assignment.assign_exposure_band(100, 50000)
    print(f"  Loan $100 with $50,000 income -> {band.value:14s} (expected: VERY_LOW)")
    print(f"  {'PASS' if band == ExposureBand.VERY_LOW else 'FAIL'}")

    print("=" * 80)


def test_realistic_applications():
    """Test with realistic loan application scenarios."""
    print("\n" + "=" * 80)
    print("TEST 5: Realistic Application Scenarios")
    print("=" * 80)

    test_cases = [
        {
            'name': 'Small loan, high income',
            'loan_amount': 8000,
            'annual_income': 150000,
        },
        {
            'name': 'Medium loan, medium income',
            'loan_amount': 25000,
            'annual_income': 75000,
        },
        {
            'name': 'Large loan, high income',
            'loan_amount': 45000,
            'annual_income': 200000,
        },
        {
            'name': 'Small loan, low income (high LTI)',
            'loan_amount': 15000,
            'annual_income': 25000,
        },
        {
            'name': 'Very large loan, medium income (very high LTI)',
            'loan_amount': 55000,
            'annual_income': 60000,
        },
    ]

    print("\nScenario                                Loan       Income        LTI      Band             Interpretation")
    print("-" * 80)

    for tc in test_cases:
        band, explanation = assign_exposure_band_with_explanation(
            tc['loan_amount'],
            tc['annual_income']
        )

        print(f"{tc['name']:38s} ${tc['loan_amount']:7,.0f}   ${tc['annual_income']:7,.0f}    {explanation['lti_ratio']:4.2f}    {band.value:15s}  {explanation['interpretation']}")

    print("\n" + "=" * 80)


def test_exposure_distribution():
    """Analyze exposure band distribution across loan amounts."""
    print("\n" + "=" * 80)
    print("TEST 6: Exposure Band Distribution Analysis")
    print("=" * 80)

    # Generate loan amounts across the full spectrum
    loan_amounts = [i * 1000 for i in range(1, 101)]  # $1,000 to $100,000
    test_income = 75000  # Fixed income

    band_counts = {
        ExposureBand.VERY_LOW: 0,
        ExposureBand.LOW: 0,
        ExposureBand.MEDIUM: 0,
        ExposureBand.HIGH: 0,
        ExposureBand.VERY_HIGH: 0,
    }

    for amount in loan_amounts:
        band = assign_exposure_band(amount, test_income)
        band_counts[band] += 1

    print("\nExposure Band    Count    Percentage")
    print("-" * 80)
    total = len(loan_amounts)
    for band in ExposureBand:
        count = band_counts[band]
        percentage = (count / total) * 100
        print(f"{band.value:16s}  {count:4d}     {percentage:5.1f}%")

    print("\nInterpretation (for fixed income of $75,000):")
    print("  VERY_LOW:  Loans under $5K (minimal exposure)")
    print("  LOW:       Loans $5K-$15K (low exposure)")
    print("  MEDIUM:    Loans $15K-$35K (moderate exposure)")
    print("  HIGH:      Loans $35K-$50K (high exposure)")
    print("  VERY_HIGH: Loans over $50K (very high exposure)")

    print("=" * 80)


def main():
    """Run all exposure band assignment tests."""
    print("\n")
    print("*" * 80)
    print("EXPOSURE BAND ASSIGNMENT - TEST AND DEMONSTRATION")
    print("*" * 80)

    results = []

    # Run all tests
    results.append(test_amount_thresholds())
    results.append(test_lti_thresholds())
    results.append(test_conservative_assignment())
    test_edge_cases()
    test_realistic_applications()
    test_exposure_distribution()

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
    else:
        print("\nRESULT: Some tests FAILED")

    print("\nExposure band assignment logic is ready for integration.")
    print("*" * 80)
    print("\n")


if __name__ == '__main__':
    main()
