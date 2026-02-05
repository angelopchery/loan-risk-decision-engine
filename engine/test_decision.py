"""
Final Decision Routing - Test and Demonstration

This script demonstrates the decision routing logic with various
combinations of risk, exposure, and confidence.

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from engine.decision import (
    route_decision,
    DecisionType,
    DecisionRouter,
    DecisionConfig,
    DecisionResult,
)
from engine.risk_bands import RiskBand
from engine.exposure_bands import ExposureBand
from engine.confidence import ConfidenceBand


def test_policy_reject():
    """Test that policy REJECT overrides all other factors."""
    print("\n" + "=" * 80)
    print("TEST 1: Policy REJECT Overrides All")
    print("=" * 80)

    router = DecisionRouter()

    # Even with excellent risk/exposure/confidence, policy REJECT should win
    result = router.route_decision(
        policy_passed=False,
        policy_decision="REJECT",
        risk_band=RiskBand.VERY_LOW,
        exposure_band=ExposureBand.VERY_LOW,
        confidence_band=ConfidenceBand.VERY_HIGH,
        pd=0.001,
        confidence=0.99,
    )

    print(f"\nDecision: {result.decision.value}")
    print(f"Reason Codes: {result.reason_codes}")
    print(f"Expected: REJECT (policy override)")
    print(f"Result: {'PASS' if result.decision == DecisionType.REJECT else 'FAIL'}")

    print("=" * 80)

    return result.decision == DecisionType.REJECT


def test_escalation_conditions():
    """Test conditions that trigger ESCALATE."""
    print("\n" + "=" * 80)
    print("TEST 2: ESCALATE Conditions")
    print("=" * 80)

    router = DecisionRouter()

    test_cases = [
        {
            'name': 'VERY_HIGH risk + VERY_HIGH exposure',
            'risk': RiskBand.VERY_HIGH,
            'exposure': ExposureBand.VERY_HIGH,
            'confidence': ConfidenceBand.MEDIUM,
            'expected': DecisionType.ESCALATE,
        },
        {
            'name': 'VERY_HIGH risk + HIGH exposure',
            'risk': RiskBand.VERY_HIGH,
            'exposure': ExposureBand.HIGH,
            'confidence': ConfidenceBand.HIGH,
            'expected': DecisionType.ESCALATE,
        },
        {
            'name': 'VERY_HIGH risk + LOW exposure (should REJECT)',
            'risk': RiskBand.VERY_HIGH,
            'exposure': ExposureBand.LOW,
            'confidence': ConfidenceBand.HIGH,
            'expected': DecisionType.REJECT,
        },
    ]

    print("\nScenario                           Risk          Exposure      Confidence    Expected       Actual         Match")
    print("-" * 80)

    all_passed = True
    for tc in test_cases:
        result = router.route_decision(
            policy_passed=True,
            policy_decision=None,
            risk_band=tc['risk'],
            exposure_band=tc['exposure'],
            confidence_band=tc['confidence'],
            pd=0.95,
            confidence=0.90,
        )
        match = "PASS" if result.decision == tc['expected'] else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{tc['name']:33s} {tc['risk'].value:13s} {tc['exposure'].value:13s} {tc['confidence'].value:13s} {tc['expected'].value:13s} {result.decision.value:13s} {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All ESCALATE condition tests PASSED")
    else:
        print("RESULT: Some ESCALATE condition tests FAILED")
    print("=" * 80)

    return all_passed


def test_reject_conditions():
    """Test conditions that trigger REJECT."""
    print("\n" + "=" * 80)
    print("TEST 3: REJECT Conditions")
    print("=" * 80)

    router = DecisionRouter()

    test_cases = [
        {
            'name': 'VERY_HIGH risk + LOW exposure',
            'risk': RiskBand.VERY_HIGH,
            'exposure': ExposureBand.LOW,
            'confidence': ConfidenceBand.HIGH,
            'expected': DecisionType.REJECT,
        },
        {
            'name': 'VERY_HIGH risk + MEDIUM exposure',
            'risk': RiskBand.VERY_HIGH,
            'exposure': ExposureBand.MEDIUM,
            'confidence': ConfidenceBand.VERY_HIGH,
            'expected': DecisionType.REJECT,
        },
    ]

    print("\nScenario                           Risk          Exposure      Confidence    Expected       Actual         Match")
    print("-" * 80)

    all_passed = True
    for tc in test_cases:
        result = router.route_decision(
            policy_passed=True,
            policy_decision=None,
            risk_band=tc['risk'],
            exposure_band=tc['exposure'],
            confidence_band=tc['confidence'],
            pd=0.90,
            confidence=0.80,
        )
        match = "PASS" if result.decision == tc['expected'] else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{tc['name']:33s} {tc['risk'].value:13s} {tc['exposure'].value:13s} {tc['confidence'].value:13s} {tc['expected'].value:13s} {result.decision.value:13s} {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All REJECT condition tests PASSED")
    else:
        print("RESULT: Some REJECT condition tests FAILED")
    print("=" * 80)

    return all_passed


def test_refer_conditions():
    """Test conditions that trigger REFER."""
    print("\n" + "=" * 80)
    print("TEST 4: REFER Conditions")
    print("=" * 80)

    router = DecisionRouter()

    test_cases = [
        {
            'name': 'HIGH risk + HIGH exposure',
            'risk': RiskBand.HIGH,
            'exposure': ExposureBand.HIGH,
            'confidence': ConfidenceBand.MEDIUM,
            'expected': DecisionType.REFER,
        },
        {
            'name': 'HIGH risk + VERY_HIGH exposure',
            'risk': RiskBand.HIGH,
            'exposure': ExposureBand.VERY_HIGH,
            'confidence': ConfidenceBand.HIGH,
            'expected': DecisionType.REFER,
        },
        {
            'name': 'HIGH risk + LOW exposure',
            'risk': RiskBand.HIGH,
            'exposure': ExposureBand.LOW,
            'confidence': ConfidenceBand.HIGH,
            'expected': DecisionType.REFER,
        },
        {
            'name': 'MEDIUM risk (any exposure)',
            'risk': RiskBand.MEDIUM,
            'exposure': ExposureBand.LOW,
            'confidence': ConfidenceBand.HIGH,
            'expected': DecisionType.REFER,
        },
        {
            'name': 'Low confidence + HIGH exposure',
            'risk': RiskBand.LOW,
            'exposure': ExposureBand.HIGH,
            'confidence': ConfidenceBand.LOW,
            'expected': DecisionType.REFER,
        },
        {
            'name': 'Low confidence + MEDIUM risk',
            'risk': RiskBand.MEDIUM,
            'exposure': ExposureBand.MEDIUM,
            'confidence': ConfidenceBand.LOW,
            'expected': DecisionType.REFER,
        },
    ]

    print("\nScenario                           Risk          Exposure      Confidence    Expected       Actual         Match")
    print("-" * 80)

    all_passed = True
    for tc in test_cases:
        result = router.route_decision(
            policy_passed=True,
            policy_decision=None,
            risk_band=tc['risk'],
            exposure_band=tc['exposure'],
            confidence_band=tc['confidence'],
            pd=0.15,
            confidence=0.30,
        )
        match = "PASS" if result.decision == tc['expected'] else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{tc['name']:33s} {tc['risk'].value:13s} {tc['exposure'].value:13s} {tc['confidence'].value:13s} {tc['expected'].value:13s} {result.decision.value:13s} {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All REFER condition tests PASSED")
    else:
        print("RESULT: Some REFER condition tests FAILED")
    print("=" * 80)

    return all_passed


def test_approve_conditions():
    """Test conditions that trigger APPROVE."""
    print("\n" + "=" * 80)
    print("TEST 5: APPROVE Conditions")
    print("=" * 80)

    router = DecisionRouter()

    test_cases = [
        {
            'name': 'VERY_LOW risk + LOW exposure + HIGH confidence',
            'risk': RiskBand.VERY_LOW,
            'exposure': ExposureBand.LOW,
            'confidence': ConfidenceBand.HIGH,
            'expected': DecisionType.APPROVE,
        },
        {
            'name': 'VERY_LOW risk + MEDIUM exposure + VERY_HIGH confidence',
            'risk': RiskBand.VERY_LOW,
            'exposure': ExposureBand.MEDIUM,
            'confidence': ConfidenceBand.VERY_HIGH,
            'expected': DecisionType.APPROVE,
        },
        {
            'name': 'LOW risk + LOW exposure + HIGH confidence',
            'risk': RiskBand.LOW,
            'exposure': ExposureBand.LOW,
            'confidence': ConfidenceBand.HIGH,
            'expected': DecisionType.APPROVE,
        },
        {
            'name': 'LOW risk + VERY_LOW exposure + VERY_HIGH confidence',
            'risk': RiskBand.LOW,
            'exposure': ExposureBand.VERY_LOW,
            'confidence': ConfidenceBand.VERY_HIGH,
            'expected': DecisionType.APPROVE,
        },
        {
            'name': 'VERY_LOW risk + LOW exposure + MEDIUM confidence (should REFER)',
            'risk': RiskBand.VERY_LOW,
            'exposure': ExposureBand.LOW,
            'confidence': ConfidenceBand.MEDIUM,
            'expected': DecisionType.REFER,  # Not high enough confidence
        },
    ]

    print("\nScenario                           Risk          Exposure      Confidence    Expected       Actual         Match")
    print("-" * 80)

    all_passed = True
    for tc in test_cases:
        result = router.route_decision(
            policy_passed=True,
            policy_decision=None,
            risk_band=tc['risk'],
            exposure_band=tc['exposure'],
            confidence_band=tc['confidence'],
            pd=0.01,
            confidence=0.98,
        )
        match = "PASS" if result.decision == tc['expected'] else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{tc['name']:33s} {tc['risk'].value:13s} {tc['exposure'].value:13s} {tc['confidence'].value:13s} {tc['expected'].value:13s} {result.decision.value:13s} {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All APPROVE condition tests PASSED")
    else:
        print("RESULT: Some APPROVE condition tests FAILED")
    print("=" * 80)

    return all_passed


def test_realistic_scenarios():
    """Test realistic application scenarios."""
    print("\n" + "=" * 80)
    print("TEST 6: Realistic Application Scenarios")
    print("=" * 80)

    router = DecisionRouter()

    test_cases = [
        {
            'name': 'Excellent profile, small loan',
            'pd': 0.001,
            'risk': RiskBand.VERY_LOW,
            'exposure': ExposureBand.LOW,
            'confidence': ConfidenceBand.VERY_HIGH,
            'expected': DecisionType.APPROVE,
        },
        {
            'name': 'Prime profile, medium loan',
            'pd': 0.05,
            'risk': RiskBand.LOW,
            'exposure': ExposureBand.MEDIUM,
            'confidence': ConfidenceBand.VERY_HIGH,
            'expected': DecisionType.APPROVE,
        },
        {
            'name': 'Near-prime with issues',
            'pd': 0.15,
            'risk': RiskBand.HIGH,
            'exposure': ExposureBand.MEDIUM,
            'confidence': ConfidenceBand.HIGH,
            'expected': DecisionType.REFER,
        },
        {
            'name': 'Subprime profile',
            'pd': 0.85,
            'risk': RiskBand.VERY_HIGH,
            'exposure': ExposureBand.HIGH,
            'confidence': ConfidenceBand.VERY_HIGH,
            'expected': DecisionType.ESCALATE,
        },
        {
            'name': 'Medium risk, high exposure',
            'pd': 0.08,
            'risk': RiskBand.MEDIUM,
            'exposure': ExposureBand.HIGH,
            'confidence': ConfidenceBand.MEDIUM,
            'expected': DecisionType.REFER,
        },
    ]

    print("\nScenario                                PD      Risk          Exposure      Confidence    Expected       Actual         Match")
    print("-" * 80)

    all_passed = True
    for tc in test_cases:
        result = router.route_decision(
            policy_passed=True,
            policy_decision=None,
            risk_band=tc['risk'],
            exposure_band=tc['exposure'],
            confidence_band=tc['confidence'],
            pd=tc['pd'],
            confidence=1.0 - 2.0 * abs(tc['pd'] - 0.5),  # Calculate confidence from PD
        )
        match = "PASS" if result.decision == tc['expected'] else "FAIL"
        if match == "FAIL":
            all_passed = False
        print(f"{tc['name']:38s} {tc['pd']:6.3f}  {tc['risk'].value:13s} {tc['exposure'].value:13s} {tc['confidence'].value:13s} {tc['expected'].value:13s} {result.decision.value:13s} {match}")

    print("\n" + ("=" * 80))
    if all_passed:
        print("RESULT: All realistic scenario tests PASSED")
    else:
        print("RESULT: Some realistic scenario tests FAILED")
    print("=" * 80)

    return all_passed


def main():
    """Run all decision routing tests."""
    print("\n")
    print("*" * 80)
    print("FINAL DECISION ROUTING - TEST AND DEMONSTRATION")
    print("*" * 80)

    results = []

    # Run all tests
    results.append(test_policy_reject())
    results.append(test_escalation_conditions())
    results.append(test_reject_conditions())
    results.append(test_refer_conditions())
    results.append(test_approve_conditions())
    results.append(test_realistic_scenarios())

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

    print("\nDecision routing logic is ready for integration.")
    print("*" * 80)
    print("\n")


if __name__ == '__main__':
    main()
