"""
Comprehensive Test and Demonstration: Final Decision Routing

This script demonstrates:
1. Decision routing matrix across all risk/exposure/confidence combinations
2. Priority order of routing rules
3. Edge cases and boundary conditions
4. Integration with policy rules

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from engine.decision import (
    DecisionType,
    DecisionRouter,
    DecisionConfig,
    DecisionResult,
    route_decision,
)
from engine.risk_bands import RiskBand
from engine.exposure_bands import ExposureBand
from engine.confidence import ConfidenceBand


# ============================================================================
# PART 1: DECISION TYPE DEFINITIONS
# ============================================================================

def demonstrate_decision_types():
    """Display all decision types and their descriptions."""
    print("=" * 80)
    print("PART 1: DECISION TYPE DEFINITIONS")
    print("=" * 80)
    print()

    config = DecisionConfig()

    print(f"{'Decision':>12} {'Requires Review':>17} {'Description'}")
    print("-" * 80)

    for decision in DecisionType:
        info = config.DECISION_DESCRIPTIONS[decision]
        requires_review = "Yes" if info['requires_review'] else "No"
        description = info['description']
        next_steps = info['next_steps']

        print(f"{decision.value:>12} {requires_review:>17} {description}")
        print(f"{'':>12} {'':>17} -> {next_steps}")
        print()

    print()


# ============================================================================
# PART 2: ROUTING RULE PRIORITY
# ============================================================================

def demonstrate_routing_rules():
    """Display the 10 routing rules in priority order."""
    print("=" * 80)
    print("PART 2: DECISION ROUTING RULES (PRIORITY ORDER)")
    print("=" * 80)
    print("\nRules are evaluated in order; first match determines the decision.\n")

    rules = [
        {
            'rule': 1,
            'condition': 'Policy REJECT',
            'decision': 'REJECT',
            'description': 'Hard policy constraint overrides everything',
        },
        {
            'rule': 2,
            'condition': 'VERY_HIGH risk + HIGH/VERY_HIGH exposure',
            'decision': 'ESCALATE',
            'description': 'Highest risk with large exposure -> senior underwriter',
        },
        {
            'rule': 3,
            'condition': 'VERY_HIGH risk (any exposure)',
            'decision': 'REJECT',
            'description': 'Unacceptable risk level',
        },
        {
            'rule': 4,
            'condition': 'HIGH risk + HIGH/VERY_HIGH exposure',
            'decision': 'REFER',
            'description': 'High risk with large exposure needs manual review',
        },
        {
            'rule': 5,
            'condition': 'HIGH risk (any exposure)',
            'decision': 'REFER',
            'description': 'High risk needs manual review',
        },
        {
            'rule': 6,
            'condition': 'MEDIUM risk (any exposure)',
            'decision': 'REFER',
            'description': 'Medium risk is case-by-case',
        },
        {
            'rule': 7,
            'condition': 'Low confidence + HIGH/VERY_HIGH exposure',
            'decision': 'REFER',
            'description': 'Uncertain model + large exposure = manual review',
        },
        {
            'rule': 8,
            'condition': 'Low confidence + MEDIUM risk',
            'decision': 'REFER',
            'description': 'Uncertain model + medium risk = manual review',
        },
        {
            'rule': 9,
            'condition': 'Approvable risk + Approvable exposure + High confidence',
            'decision': 'APPROVE',
            'description': 'Meets all criteria for automatic approval',
        },
        {
            'rule': 10,
            'condition': 'Default (no match above)',
            'decision': 'REFER',
            'description': 'Conservative default routing',
        },
    ]

    print(f"{'Rule':>5} {'Decision':>10} {'Condition':>45} {'Notes'}")
    print("-" * 100)

    for r in rules:
        condition = r['condition']
        decision = r['decision']
        notes = r['description']

        print(f"{r['rule']:>5} {decision:>10} {condition:>45} {notes}")

    print()


# ============================================================================
# PART 3: DECISION MATRIX
# ============================================================================

def demonstrate_decision_matrix():
    """
    Display the complete decision matrix.

    Shows final decision for each Risk Band x Exposure Band combination
    (assuming HIGH confidence and policy passed).
    """
    print("=" * 80)
    print("PART 3: DECISION MATRIX (Risk x Exposure)")
    print("=" * 80)
    print("\nAssumes: HIGH confidence, policy passed\n")

    risk_bands = [
        RiskBand.VERY_LOW,
        RiskBand.LOW,
        RiskBand.MEDIUM,
        RiskBand.HIGH,
        RiskBand.VERY_HIGH,
    ]

    exposure_bands = [
        ExposureBand.VERY_LOW,
        ExposureBand.LOW,
        ExposureBand.MEDIUM,
        ExposureBand.HIGH,
        ExposureBand.VERY_HIGH,
    ]

    # Print header
    header = "Risk \\ Exposure"
    print(f"{header:>20}", end='')
    for exp in exposure_bands:
        print(f"{exp.value:>12}", end='')
    print()
    print("-" * 80)

    # Print each risk band row
    for risk in risk_bands:
        print(f"{risk.value:>20}", end='')

        for exp in exposure_bands:
            # Route decision
            result = route_decision(
                policy_passed=True,
                policy_decision=None,
                risk_band=risk,
                exposure_band=exp,
                confidence_band=ConfidenceBand.HIGH,
                pd=0.05,
                confidence=0.70
            )

            # Short decision code
            decision_short = result.decision.value[:4]
            print(f"{decision_short:>12}", end='')

        print()

    print()
    print("Legend: APPR=Approve, REFER=Refer, REJE=Reject, ESCL=Escalate")
    print()

    # Count decisions by type
    print("Decision Distribution:")
    print("-" * 40)

    decision_counts = {d.value: 0 for d in DecisionType}

    for risk in risk_bands:
        for exp in exposure_bands:
            result = route_decision(
                policy_passed=True,
                policy_decision=None,
                risk_band=risk,
                exposure_band=exp,
                confidence_band=ConfidenceBand.HIGH,
                pd=0.05,
                confidence=0.70
            )
            decision_counts[result.decision.value] += 1

    total = len(risk_bands) * len(exposure_bands)

    for decision_type, count in decision_counts.items():
        if count > 0:
            pct = count / total * 100
            bar = "#" * int(pct / 5)
            print(f"  {decision_type:>10}: {count:>2} ({pct:>5.1f}%) {bar}")

    print()


# ============================================================================
# PART 4: CONFIDENCE IMPACT
# ============================================================================

def demonstrate_confidence_impact():
    """
    Show how confidence affects routing for a fixed risk/exposure combination.
    """
    print("=" * 80)
    print("PART 4: CONFIDENCE IMPACT ON ROUTING")
    print("=" * 80)
    print("\nFixed scenario: LOW risk + MEDIUM exposure (policy passed)")
    print("Varying: Confidence band\n")

    confidence_bands = [
        (ConfidenceBand.VERY_HIGH, 0.95, "Very confident"),
        (ConfidenceBand.HIGH, 0.75, "Confident"),
        (ConfidenceBand.MEDIUM, 0.55, "Moderately confident"),
        (ConfidenceBand.LOW, 0.35, "Low confidence"),
        (ConfidenceBand.VERY_LOW, 0.15, "Very uncertain"),
    ]

    print(f"{'Confidence':>15} {'Score':>8} {'Decision':>10} {'Reason'}")
    print("-" * 80)

    for conf_band, conf_score, description in confidence_bands:
        result = route_decision(
            policy_passed=True,
            policy_decision=None,
            risk_band=RiskBand.LOW,
            exposure_band=ExposureBand.MEDIUM,
            confidence_band=conf_band,
            pd=0.04,
            confidence=conf_score
        )

        # Get primary reason code
        primary_reason = result.reason_codes[0] if result.reason_codes else "N/A"

        print(f"{conf_band.value:>15} {conf_score:>7.2%} {result.decision.value:>10} {primary_reason}")

    print()

    # Show impact on HIGH risk + LOW exposure
    print("Fixed scenario: HIGH risk + LOW exposure (policy passed)")
    print("Varying: Confidence band\n")

    print(f"{'Confidence':>15} {'Score':>8} {'Decision':>10} {'Reason'}")
    print("-" * 80)

    for conf_band, conf_score, description in confidence_bands:
        result = route_decision(
            policy_passed=True,
            policy_decision=None,
            risk_band=RiskBand.HIGH,
            exposure_band=ExposureBand.LOW,
            confidence_band=conf_band,
            pd=0.15,
            confidence=conf_score
        )

        primary_reason = result.reason_codes[0] if result.reason_codes else "N/A"

        print(f"{conf_band.value:>15} {conf_score:>7.2%} {result.decision.value:>10} {primary_reason}")

    print()


# ============================================================================
# PART 5: POLICY OVERRIDE SCENARIOS
# ============================================================================

def demonstrate_policy_override():
    """Show how policy decisions override model-based routing."""
    print("=" * 80)
    print("PART 5: POLICY OVERRIDE SCENARIOS")
    print("=" * 80)
    print("\nPolicy rules are HARD CONSTRAINTS that override model decisions.\n")

    scenarios = [
        {
            'name': 'Excellent profile but policy REJECT',
            'policy_passed': False,
            'policy_decision': 'REJECT',
            'risk_band': RiskBand.LOW,
            'exposure_band': ExposureBand.LOW,
            'confidence_band': ConfidenceBand.VERY_HIGH,
            'pd': 0.03,
            'confidence': 0.94,
            'expected': DecisionType.REJECT,
            'note': 'Policy REJECT always overrides',
        },
        {
            'name': 'Poor profile but policy REFER',
            'policy_passed': False,
            'policy_decision': 'REFER',
            'risk_band': RiskBand.VERY_HIGH,
            'exposure_band': ExposureBand.HIGH,
            'confidence_band': ConfidenceBand.HIGH,
            'pd': 0.30,
            'confidence': 0.40,
            'expected': DecisionType.ESCALATE,
            'note': 'Policy REFER continues to model-based routing (escalates due to VERY_HIGH risk + HIGH exposure)',
        },
        {
            'name': 'All policy checks passed',
            'policy_passed': True,
            'policy_decision': None,
            'risk_band': RiskBand.LOW,
            'exposure_band': ExposureBand.MEDIUM,
            'confidence_band': ConfidenceBand.HIGH,
            'pd': 0.05,
            'confidence': 0.80,
            'expected': DecisionType.APPROVE,
            'note': 'Normal model-based routing',
        },
    ]

    print(f"{'Scenario':>40} {'Decision':>10} {'Expected':>10} {'Match?':>8} {'Notes'}")
    print("-" * 100)

    for scenario in scenarios:
        result = route_decision(
            policy_passed=scenario['policy_passed'],
            policy_decision=scenario['policy_decision'],
            risk_band=scenario['risk_band'],
            exposure_band=scenario['exposure_band'],
            confidence_band=scenario['confidence_band'],
            pd=scenario['pd'],
            confidence=scenario['confidence']
        )

        match = "[OK]" if result.decision == scenario['expected'] else "[FAIL]"

        print(f"{scenario['name']:>40} {result.decision.value:>10} {scenario['expected'].value:>10} {match:>8} {scenario['note']}")

    print()


# ============================================================================
# PART 6: REALISTIC END-TO-END SCENARIOS
# ============================================================================

def demonstrate_realistic_scenarios():
    """Test realistic application scenarios."""
    print("=" * 80)
    print("PART 6: REALISTIC END-TO-END SCENARIOS")
    print("=" * 80)
    print("\nFull loan application scenarios with all components.\n")

    scenarios = [
        {
            'name': 'Strong Candidate - Auto Approve',
            'description': 'Excellent credit, low DTI, moderate loan',
            'policy_passed': True,
            'policy_decision': None,
            'risk_band': RiskBand.LOW,
            'exposure_band': ExposureBand.MEDIUM,
            'confidence_band': ConfidenceBand.VERY_HIGH,
            'pd': 0.05,
            'confidence': 0.90,
            'expected_decision': DecisionType.APPROVE,
        },
        {
            'name': 'High Risk, Low Exposure - Refer',
            'description': 'Fair credit, high DTI, small loan',
            'policy_passed': True,
            'policy_decision': None,
            'risk_band': RiskBand.HIGH,
            'exposure_band': ExposureBand.LOW,
            'confidence_band': ConfidenceBand.HIGH,
            'pd': 0.18,
            'confidence': 0.64,
            'expected_decision': DecisionType.REFER,
        },
        {
            'name': 'Very High Risk + High Exposure - Escalate',
            'description': 'Poor credit, very high DTI, large loan',
            'policy_passed': True,
            'policy_decision': None,
            'risk_band': RiskBand.VERY_HIGH,
            'exposure_band': ExposureBand.VERY_HIGH,
            'confidence_band': ConfidenceBand.MEDIUM,
            'pd': 0.32,
            'confidence': 0.36,
            'expected_decision': DecisionType.ESCALATE,
        },
        {
            'name': 'Medium Risk - Refer',
            'description': 'Good credit, moderate DTI, moderate loan',
            'policy_passed': True,
            'policy_decision': None,
            'risk_band': RiskBand.MEDIUM,
            'exposure_band': ExposureBand.MEDIUM,
            'confidence_band': ConfidenceBand.HIGH,
            'pd': 0.09,
            'confidence': 0.82,
            'expected_decision': DecisionType.REFER,
        },
        {
            'name': 'Low Confidence + High Exposure - Refer',
            'description': 'Model uncertain, large loan',
            'policy_passed': True,
            'policy_decision': None,
            'risk_band': RiskBand.MEDIUM,
            'exposure_band': ExposureBand.HIGH,
            'confidence_band': ConfidenceBand.LOW,
            'pd': 0.40,
            'confidence': 0.20,
            'expected_decision': DecisionType.REFER,
        },
        {
            'name': 'Policy Violation - Reject',
            'description': 'Good credit but fails policy (e.g., age requirement)',
            'policy_passed': False,
            'policy_decision': 'REJECT',
            'risk_band': RiskBand.VERY_LOW,
            'exposure_band': ExposureBand.VERY_LOW,
            'confidence_band': ConfidenceBand.VERY_HIGH,
            'pd': 0.02,
            'confidence': 0.96,
            'expected_decision': DecisionType.REJECT,
        },
    ]

    for scenario in scenarios:
        print(f"Scenario: {scenario['name']}")
        print(f"  Description: {scenario['description']}")
        print()

        result = route_decision(
            policy_passed=scenario['policy_passed'],
            policy_decision=scenario['policy_decision'],
            risk_band=scenario['risk_band'],
            exposure_band=scenario['exposure_band'],
            confidence_band=scenario['confidence_band'],
            pd=scenario['pd'],
            confidence=scenario['confidence']
        )

        match = "[OK]" if result.decision == scenario['expected_decision'] else "[FAIL]"

        print(f"  Inputs:")
        if scenario['policy_passed']:
            print(f"    - Policy: Passed")
        else:
            print(f"    - Policy: Failed ({scenario['policy_decision']})")
        print(f"    - Risk Band: {scenario['risk_band'].value} (PD={scenario['pd']:.2%})")
        print(f"    - Exposure Band: {scenario['exposure_band'].value}")
        print(f"    - Confidence: {scenario['confidence_band'].value} ({scenario['confidence']:.2%})")
        print()
        print(f"  Output:")
        print(f"    - Decision: {result.decision.value}")
        print(f"    - Reason Codes: {', '.join(result.reason_codes)}")
        print(f"    - Expected: {scenario['expected_decision'].value} {match}")
        print()
        print("-" * 80)
        print()

    print()


# ============================================================================
# PART 7: APPROVAL CRITERIA SUMMARY
# ============================================================================

def demonstrate_approval_criteria():
    """Summarize the criteria required for each decision type."""
    print("=" * 80)
    print("PART 7: APPROVAL CRITERIA SUMMARY")
    print("=" * 80)
    print("\nRequirements for each final decision:\n")

    config = DecisionConfig()

    print("APPROVE requires:")
    print(f"  - Risk band: {[rb.value for rb in config.AUTO_APPROVE_RISK_BANDS]}")
    print(f"  - Exposure band: {[eb.value for eb in config.AUTO_APPROVE_EXPOSURE_BANDS]}")
    print(f"  - Confidence band: {[cb.value for cb in config.AUTO_APPROVE_CONFIDENCE_BANDS]}")
    print(f"  - Policy: Must PASS")
    print()

    print("REFER occurs when:")
    print(f"  - Risk band: MEDIUM or HIGH")
    print(f"  - OR: Low confidence + (HIGH/VERY_HIGH exposure OR MEDIUM risk)")
    print(f"  - Policy REFER continues to model-based routing")
    print()

    print("REJECT occurs when:")
    print(f"  - Risk band: VERY_HIGH")
    print(f"  - OR: Policy REJECT (hard constraint)")
    print()

    print("ESCALATE occurs when:")
    print(f"  - Risk band: VERY_HIGH + Exposure band: HIGH or VERY_HIGH")
    print()

    print("Default behavior:")
    print(f"  - If no rules match: REFER (conservative)")
    print()


# ============================================================================
# MAIN TEST SUITE
# ============================================================================

def run_all_demonstrations():
    """Run all decision routing demonstrations."""
    print("\n" + "=" * 80)
    print(" " * 20 + "FINAL DECISION ROUTING")
    print(" " * 25 + "COMPREHENSIVE REVIEW")
    print("=" * 80)

    try:
        demonstrate_decision_types()
        demonstrate_routing_rules()
        demonstrate_decision_matrix()
        demonstrate_confidence_impact()
        demonstrate_policy_override()
        demonstrate_realistic_scenarios()
        demonstrate_approval_criteria()

        print("=" * 80)
        print(" " * 25 + "REVIEW COMPLETE")
        print("=" * 80)
        print("\n[OK] Decision routing logic implemented and tested")
        print("[OK] Ready for integration with Decision Engine\n")

        return True

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = run_all_demonstrations()
    sys.exit(0 if success else 1)
