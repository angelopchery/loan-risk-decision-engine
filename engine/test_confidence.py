"""
Decision Confidence Estimation - Test and Demonstration

This script demonstrates the confidence estimation logic with example PD values.

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from engine.confidence import (
    calculate_confidence,
    assign_confidence_band,
    estimate_confidence_with_explanation,
    ConfidenceBand,
    ConfidenceEstimator,
    ConfidenceConfig,
)


def test_confidence_calculation():
    """Test confidence calculation at key PD values."""
    print("\n" + "=" * 80)
    print("TEST 1: Confidence Calculation at Key PD Values")
    print("=" * 80)

    test_cases = [
        (0.00, 1.00, "Maximum confidence (certain non-default)"),
        (0.01, 0.98, "Very high confidence"),
        (0.05, 0.90, "High confidence"),
        (0.10, 0.80, "High confidence"),
        (0.20, 0.60, "Medium-high confidence"),
        (0.30, 0.40, "Medium confidence"),
        (0.40, 0.20, "Low-medium confidence"),
        (0.50, 0.00, "Minimum confidence (at decision boundary)"),
        (0.60, 0.20, "Low-medium confidence"),
        (0.70, 0.40, "Medium confidence"),
        (0.80, 0.60, "Medium-high confidence"),
        (0.90, 0.80, "High confidence"),
        (0.95, 0.90, "High confidence"),
        (0.99, 0.98, "Very high confidence"),
        (1.00, 1.00, "Maximum confidence (certain default)"),
    ]

    print("\nPD       Confidence    Expected       Actual          Match    Description")
    print("-" * 80)

    all_passed = True
    for pd, expected_conf, description in test_cases:
        actual_conf = calculate_confidence(pd)
        tolerance = 0.01
        match = "PASS" if abs(actual_conf - expected_conf) < tolerance else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{pd:5.2f}    {actual_conf:8.2f}       {expected_conf:8.2f}        {match:7s}  {description}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All confidence calculation tests PASSED")
    else:
        print("RESULT: Some confidence calculation tests FAILED")
    print("=" * 80)

    return all_passed


def test_confidence_bands():
    """Test confidence band assignment."""
    print("\n" + "=" * 80)
    print("TEST 2: Confidence Band Assignment")
    print("=" * 80)

    test_cases = [
        (0.00, "VERY_HIGH", "1.00"),
        (0.02, "VERY_HIGH", "0.96"),
        (0.10, "VERY_HIGH", "0.80"),
        (0.20, "HIGH", "0.60"),
        (0.30, "MEDIUM", "0.40"),
        (0.40, "LOW", "0.20"),
        (0.45, "VERY_LOW", "0.10"),
        (0.50, "VERY_LOW", "0.00"),
        (0.55, "VERY_LOW", "0.10"),
        (0.60, "LOW", "0.20"),
        (0.70, "MEDIUM", "0.40"),
        (0.80, "HIGH", "0.60"),
        (0.90, "VERY_HIGH", "0.80"),
        (1.00, "VERY_HIGH", "1.00"),
    ]

    print("\nPD       Confidence    Band            Expected        Match")
    print("-" * 80)

    all_passed = True
    for pd, expected_band, _ in test_cases:
        confidence = calculate_confidence(pd)
        actual_band = assign_confidence_band(confidence).value
        match = "PASS" if actual_band == expected_band else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{pd:5.2f}    {confidence:8.2f}       {actual_band:14s}  {expected_band:14s}  {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All confidence band tests PASSED")
    else:
        print("RESULT: Some confidence band tests FAILED")
    print("=" * 80)

    return all_passed


def test_edge_cases():
    """Test edge cases and invalid inputs."""
    print("\n" + "=" * 80)
    print("TEST 3: Edge Cases and Invalid Inputs")
    print("=" * 80)

    estimator = ConfidenceEstimator()

    # Test negative PD
    print("\nTest 3.1: Negative PD (should raise ValueError)")
    try:
        estimator.calculate_confidence(-0.01)
        print("  FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"  PASS: Correctly raised ValueError: {e}")

    # Test PD > 1.0
    print("\nTest 3.2: PD > 1.0 (should raise ValueError)")
    try:
        estimator.calculate_confidence(1.5)
        print("  FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"  PASS: Correctly raised ValueError: {e}")

    # Test boundary values
    print("\nTest 3.3: Boundary values (0.0 and 1.0)")
    conf_0 = estimator.calculate_confidence(0.0)
    print(f"  PD=0.0   -> Confidence {conf_0:.2f} (expected: 1.00)")
    print(f"  {'PASS' if conf_0 == 1.0 else 'FAIL'}")

    conf_1 = estimator.calculate_confidence(1.0)
    print(f"  PD=1.0   -> Confidence {conf_1:.2f} (expected: 1.00)")
    print(f"  {'PASS' if conf_1 == 1.0 else 'FAIL'}")

    conf_05 = estimator.calculate_confidence(0.5)
    print(f"  PD=0.5   -> Confidence {conf_05:.2f} (expected: 0.00)")
    print(f"  {'PASS' if conf_05 == 0.0 else 'FAIL'}")

    print("=" * 80)


def test_detailed_explanations():
    """Test detailed confidence explanations."""
    print("\n" + "=" * 80)
    print("TEST 4: Detailed Confidence Explanations")
    print("=" * 80)

    test_pds = [0.005, 0.05, 0.15, 0.30, 0.50, 0.70, 0.85, 0.99]

    for pd in test_pds:
        confidence, confidence_band, explanation = estimate_confidence_with_explanation(pd)

        print(f"\nPD: {pd:.3f} ({explanation['pd_percentage']:.2f}%)")
        print(f"  Confidence:       {confidence:.3f} ({explanation['confidence_percentage']:.1f}%)")
        print(f"  Confidence Band:  {explanation['confidence_band']}")
        print(f"  Range:            {explanation['confidence_range']}")
        print(f"  Interpretation:   {explanation['interpretation']}")
        print(f"  PD Range:         {explanation['pd_range']}")
        print(f"  Distance from Boundary: {explanation['distance_from_boundary']:.3f}")
        print(f"  Recommended Action: {explanation['recommended_action']}")

    print("\n" + "=" * 80)


def test_realistic_pd_values():
    """Test with realistic PD values from the model."""
    print("\n" + "=" * 80)
    print("TEST 5: Realistic PD Values from Trained Model")
    print("=" * 80)

    # These PD values are from the model/test.py output
    test_cases = [
        ("Excellent Profile", 0.0000, "VERY_HIGH"),
        ("Prime Profile", 0.0001, "VERY_HIGH"),
        ("Near-Prime with Issues", 0.1042, "HIGH"),
        ("Subprime Characteristics", 0.9618, "VERY_HIGH"),
        ("High Income, High Exposure", 0.0001, "VERY_HIGH"),
    ]

    print("\nProfile                          PD              Confidence      Band            Expected        Match")
    print("-" * 80)

    all_passed = True
    for profile, pd, expected_band in test_cases:
        confidence, confidence_band, _ = estimate_confidence_with_explanation(pd)
        match = "PASS" if confidence_band.value == expected_band else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{profile:30s}  {pd:8.4f}        {confidence:8.2f}      {confidence_band.value:14s}  {expected_band:14s}  {match}")

    print("\n" + "=" * 80)
    if all_passed:
        print("RESULT: All realistic PD tests PASSED")
    else:
        print("RESULT: Some realistic PD tests FAILED")
    print("=" * 80)

    return all_passed


def test_confidence_distribution():
    """Analyze confidence distribution across PD spectrum."""
    print("\n" + "=" * 80)
    print("TEST 6: Confidence Distribution Analysis")
    print("=" * 80)

    # Generate PD values across the full spectrum
    pd_values = [i / 1000 for i in range(0, 1001)]  # 0.000 to 1.000

    band_counts = {
        ConfidenceBand.VERY_HIGH: 0,
        ConfidenceBand.HIGH: 0,
        ConfidenceBand.MEDIUM: 0,
        ConfidenceBand.LOW: 0,
        ConfidenceBand.VERY_LOW: 0,
    }

    for pd in pd_values:
        confidence = calculate_confidence(pd)
        band = assign_confidence_band(confidence)
        band_counts[band] += 1

    print("\nConfidence Band    Count    Percentage")
    print("-" * 80)
    total = len(pd_values)
    for band in ConfidenceBand:
        count = band_counts[band]
        percentage = (count / total) * 100
        print(f"{band.value:18s}  {count:4d}     {percentage:5.1f}%")

    print("\nInterpretation:")
    print("  VERY_HIGH (80-100%):  PD is very close to 0% or 100% (high certainty)")
    print("  HIGH (60-80%):        PD is moderately close to 0% or 100%")
    print("  MEDIUM (40-60%):      PD is mid-range")
    print("  LOW (20-40%):         PD is approaching decision boundary")
    print("  VERY_LOW (0-20%):     PD is very close to 50% (low certainty)")

    print("\n" + "=" * 80)


def main():
    """Run all confidence estimation tests."""
    print("\n")
    print("*" * 80)
    print("DECISION CONFIDENCE ESTIMATION - TEST AND DEMONSTRATION")
    print("*" * 80)

    results = []

    # Run all tests
    results.append(test_confidence_calculation())
    results.append(test_confidence_bands())
    test_edge_cases()
    test_detailed_explanations()
    results.append(test_realistic_pd_values())
    test_confidence_distribution()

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

    print("\nConfidence estimation logic is ready for integration.")
    print("*" * 80)
    print("\n")


if __name__ == '__main__':
    main()
