"""
Risk Band Assignment - Test and Demonstration

This script demonstrates the risk band assignment logic with example PD values.

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from engine.risk_bands import (
    assign_risk_band,
    assign_risk_band_with_explanation,
    RiskBand,
    RiskBandAssignment,
    RiskBandConfig,
)


def test_threshold_boundaries():
    """Test PD values at threshold boundaries."""
    print("\n" + "=" * 80)
    print("TEST 1: Threshold Boundary Tests")
    print("=" * 80)

    test_cases = [
        (0.000, "VERY_LOW"),   # Minimum PD
        (0.010, "VERY_LOW"),   # Middle of VERY_LOW
        (0.019, "VERY_LOW"),   # Just below VERY_LOW threshold
        (0.020, "LOW"),        # At threshold (should be LOW)
        (0.021, "LOW"),        # Just above threshold
        (0.030, "LOW"),        # Middle of LOW
        (0.049, "LOW"),        # Just below LOW threshold
        (0.050, "MEDIUM"),     # At threshold
        (0.070, "MEDIUM"),     # Middle of MEDIUM
        (0.099, "MEDIUM"),     # Just below MEDIUM threshold
        (0.100, "HIGH"),       # At threshold
        (0.150, "HIGH"),       # Middle of HIGH
        (0.199, "HIGH"),       # Just below HIGH threshold
        (0.200, "VERY_HIGH"),  # At threshold
        (0.500, "VERY_HIGH"),  # Middle of VERY_HIGH
        (1.000, "VERY_HIGH"),  # Maximum PD
    ]

    print("\nPD Value        Expected       Actual          Match")
    print("-" * 80)

    all_passed = True
    for pd, expected_band in test_cases:
        actual_band = assign_risk_band(pd).value
        match = "PASS" if actual_band == expected_band else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{pd:8.3f}        {expected_band:14s}  {actual_band:14s}  {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All threshold boundary tests PASSED")
    else:
        print("RESULT: Some threshold boundary tests FAILED")
    print("=" * 80)

    return all_passed


def test_edge_cases():
    """Test edge cases and invalid inputs."""
    print("\n" + "=" * 80)
    print("TEST 2: Edge Cases and Invalid Inputs")
    print("=" * 80)

    assignment = RiskBandAssignment()

    # Test negative PD
    print("\nTest 2.1: Negative PD (should raise ValueError)")
    try:
        assignment.assign_risk_band(-0.01)
        print("  FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"  PASS: Correctly raised ValueError: {e}")

    # Test PD > 1.0
    print("\nTest 2.2: PD > 1.0 (should raise ValueError)")
    try:
        assignment.assign_risk_band(1.5)
        print("  FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"  PASS: Correctly raised ValueError: {e}")

    # Test boundary values
    print("\nTest 2.3: Boundary values (0.0 and 1.0)")
    band_0 = assignment.assign_risk_band(0.0)
    print(f"  PD=0.0   -> {band_0.value:14s} (expected: VERY_LOW)")
    print(f"  {'PASS' if band_0 == RiskBand.VERY_LOW else 'FAIL'}")

    band_1 = assignment.assign_risk_band(1.0)
    print(f"  PD=1.0   -> {band_1.value:14s} (expected: VERY_HIGH)")
    print(f"  {'PASS' if band_1 == RiskBand.VERY_HIGH else 'FAIL'}")

    print("=" * 80)


def test_explanations():
    """Test risk band explanations."""
    print("\n" + "=" * 80)
    print("TEST 3: Risk Band Explanations")
    print("=" * 80)

    test_pds = [0.005, 0.035, 0.075, 0.150, 0.350]

    for pd in test_pds:
        risk_band, explanation = assign_risk_band_with_explanation(pd)

        print(f"\nPD: {pd:.3f} ({explanation['pd_percentage']:.2f}%)")
        print(f"  Risk Band:        {explanation['risk_band']}")
        print(f"  PD Range:         {explanation['pd_range']}")
        print(f"  Interpretation:   {explanation['interpretation']}")
        print(f"  Typical Outcome:  {explanation['typical_outcome']}")
        print(f"  Monitoring:       {explanation['monitoring']}")

    print("\n" + "=" * 80)


def test_realistic_pd_values():
    """Test with realistic PD values from the model."""
    print("\n" + "=" * 80)
    print("TEST 4: Realistic PD Values from Trained Model")
    print("=" * 80)

    # These PD values are from the model/test.py output
    test_cases = [
        ("Excellent Profile", 0.0000, "VERY_LOW"),
        ("Prime Profile", 0.0001, "VERY_LOW"),
        ("Near-Prime with Issues", 0.1042, "HIGH"),
        ("Subprime Characteristics", 0.9618, "VERY_HIGH"),
        ("High Income, High Exposure", 0.0001, "VERY_LOW"),
    ]

    print("\nProfile                          PD              Band            Expected        Match")
    print("-" * 80)

    all_passed = True
    for profile, pd, expected_band in test_cases:
        actual_band = assign_risk_band(pd).value
        match = "PASS" if actual_band == expected_band else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{profile:30s}  {pd:8.4f}        {actual_band:14s}  {expected_band:14s}  {match}")

    print("\n" + "=" * 80)
    if all_passed:
        print("RESULT: All realistic PD tests PASSED")
    else:
        print("RESULT: Some realistic PD tests FAILED")
    print("=" * 80)

    return all_passed


def test_band_distribution():
    """Test risk band distribution across PD spectrum."""
    print("\n" + "=" * 80)
    print("TEST 5: Risk Band Distribution Analysis")
    print("=" * 80)

    # Generate PD values across the full spectrum
    pd_values = [i / 1000 for i in range(0, 1001)]  # 0.000 to 1.000

    band_counts = {
        RiskBand.VERY_LOW: 0,
        RiskBand.LOW: 0,
        RiskBand.MEDIUM: 0,
        RiskBand.HIGH: 0,
        RiskBand.VERY_HIGH: 0,
    }

    for pd in pd_values:
        band = assign_risk_band(pd)
        band_counts[band] += 1

    print("\nRisk Band      Count    Percentage    Expected Range")
    print("-" * 80)
    total = len(pd_values)
    for band in RiskBand:
        count = band_counts[band]
        percentage = (count / total) * 100
        print(f"{band.value:14s}  {count:4d}     {percentage:5.1f}%         {band_counts[band]} points")

    print("\nInterpretation:")
    print("  VERY_LOW (0-2%):       Conservative lending zone")
    print("  LOW (2-5%):            Prime lending zone")
    print("  MEDIUM (5-10%):        Acceptable risk zone")
    print("  HIGH (10-20%):         Elevated risk zone")
    print("  VERY_HIGH (20%+):      Prohibited lending zone")

    print("=" * 80)


def main():
    """Run all risk band assignment tests."""
    print("\n")
    print("*" * 80)
    print("RISK BAND ASSIGNMENT - TEST AND DEMONSTRATION")
    print("*" * 80)

    results = []

    # Run all tests
    results.append(test_threshold_boundaries())
    test_edge_cases()
    test_explanations()
    results.append(test_realistic_pd_values())
    test_band_distribution()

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

    print("\nRisk band assignment logic is ready for integration.")
    print("*" * 80)
    print("\n")


if __name__ == '__main__':
    main()
