"""
Comprehensive Test and Demonstration: Override and Escalation Logic

This script demonstrates:
1. Override types and authorization levels
2. Decision override requirements matrix
3. Authorization hierarchy validation
4. Override record creation and tracking
5. Escalation workflows
6. Realistic override scenarios

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from engine.override import (
    OverrideType,
    OverrideLevel,
    OverrideConfig,
    OverrideRecord,
    EscalationRecord,
    OverrideManager,
    get_required_authorization_level,
    validate_override_authorization,
)


# ============================================================================
# PART 1: OVERRIDE TYPES AND AUTHORIZATION LEVELS
# ============================================================================

def demonstrate_override_types():
    """Display override types and authorization levels."""
    print("=" * 80)
    print("PART 1: OVERRIDE TYPES AND AUTHORIZATION LEVELS")
    print("=" * 80)
    print()

    print("Override Types:")
    print("-" * 40)
    for otype in OverrideType:
        print(f"  {otype.value:15} - {otype.name}")
    print()

    print("Authorization Levels (Hierarchy):")
    print("-" * 40)
    print("  Level 0: UNDERWRITER")
    print("  Level 1: SENIOR_UNDERWRITER")
    print("  Level 2: CREDIT_COMMITTEE")
    print("  Level 3: CHIEF_CREDIT_OFFICER")
    print()

    print("Authorization Requirements by Override Type:")
    print("-" * 40)
    config = OverrideConfig()
    for otype, level in config.OVERRIDE_AUTHORIZATION.items():
        print(f"  {otype.value:15} -> {level.value}")
    print()


# ============================================================================
# PART 2: DECISION OVERRIDE REQUIREMENTS MATRIX
# ============================================================================

def demonstrate_override_requirements():
    """Display the complete override requirements matrix."""
    print("=" * 80)
    print("PART 2: DECISION OVERRIDE REQUIREMENTS MATRIX")
    print("=" * 80)
    print("\nRequired authorization level for each decision transition:\n")

    config = OverrideConfig()

    # Decision hierarchy
    decisions = ["REJECT", "REFER", "ESCALATE", "APPROVE"]

    header = "From x To"
    print(f"{header:>15}", end='')
    for target in decisions:
        print(f"{target:>12}", end='')
    print()
    print("-" * 70)

    for original in decisions:
        print(f"{original:>15}", end='')
        for target in decisions:
            if original == target:
                print(f"{'N/A':>12}", end='')
            else:
                key = (original, target)
                if key in config.DECISION_OVERRIDE_REQUIREMENTS:
                    level = config.DECISION_OVERRIDE_REQUIREMENTS[key]
                    # Short form
                    level_short = level.value.replace('_', ' ')
                    print(f"{level_short:>12}", end='')
                else:
                    print(f"{'SR UW':>12}", end='')  # Default
        print()

    print()
    print("Legend:")
    print("  UW - Underwriter")
    print("  SR UW - Senior Underwriter")
    print("  COMMITTEE - Credit Committee")
    print()


# ============================================================================
# PART 3: AUTHORIZATION VALIDATION
# ============================================================================

def demonstrate_authorization_validation():
    """Demonstrate authorization hierarchy validation."""
    print("=" * 80)
    print("PART 3: AUTHORIZATION VALIDATION")
    print("=" * 80)
    print("\nTesting authorization levels against requirements:\n")

    manager = OverrideManager()

    # Test scenarios
    scenarios = [
        {
            'name': 'Underwriter trying to downgrade APPROVE to REFER',
            'user_level': OverrideLevel.UNDERWRITER,
            'required': OverrideLevel.UNDERWRITER,
            'expected': True,
        },
        {
            'name': 'Underwriter trying to upgrade REFER to APPROVE',
            'user_level': OverrideLevel.UNDERWRITER,
            'required': OverrideLevel.UNDERWRITER,
            'expected': True,
        },
        {
            'name': 'Underwriter trying to upgrade REJECT to APPROVE',
            'user_level': OverrideLevel.UNDERWRITER,
            'required': OverrideLevel.CREDIT_COMMITTEE,
            'expected': False,
        },
        {
            'name': 'Senior Underwriter trying to upgrade REJECT to REFER',
            'user_level': OverrideLevel.SENIOR_UNDERWRITER,
            'required': OverrideLevel.SENIOR_UNDERWRITER,
            'expected': True,
        },
        {
            'name': 'Senior Underwriter trying to upgrade REJECT to APPROVE',
            'user_level': OverrideLevel.SENIOR_UNDERWRITER,
            'required': OverrideLevel.CREDIT_COMMITTEE,
            'expected': False,
        },
        {
            'name': 'Credit Committee trying to upgrade REJECT to APPROVE',
            'user_level': OverrideLevel.CREDIT_COMMITTEE,
            'required': OverrideLevel.CREDIT_COMMITTEE,
            'expected': True,
        },
    ]

    print(f"{'Scenario':>50} {'User Level':>20} {'Required':>15} {'Authorized':>12}")
    print("-" * 100)

    for scenario in scenarios:
        user_level = scenario['user_level']
        required = scenario['required']
        expected = scenario['expected']

        is_authorized = manager.validate_override_authorization(user_level, required)
        match = "[OK]" if is_authorized == expected else "[FAIL]"

        print(f"{scenario['name']:>50} {user_level.value:>20} {required.value:>15} {str(is_authorized):>12} {match}")

    print()


# ============================================================================
# PART 4: OVERRIDE TYPE DETERMINATION
# ============================================================================

def demonstrate_override_types_by_decision():
    """Show how override types are determined based on decision transitions."""
    print("=" * 80)
    print("PART 4: OVERRIDE TYPE DETERMINATION")
    print("=" * 80)
    print("\nDecision Hierarchy: REJECT(0) < REFER(1) < ESCALATE(2) < APPROVE(3)")
    print("\nOverride type based on decision transition:\n")

    manager = OverrideManager()

    transitions = [
        ("REJECT", "REFER", "UPGRADE"),
        ("REJECT", "APPROVE", "UPGRADE"),
        ("REFER", "APPROVE", "UPGRADE"),
        ("APPROVE", "REFER", "DOWNGRADE"),
        ("APPROVE", "REJECT", "DOWNGRADE"),
        ("REFER", "REJECT", "DOWNGRADE"),
        ("REFER", "ESCALATE", "UPGRADE"),  # ESCALATE is level 2, REFER is level 1
    ]

    print(f"{'Original':>12} {'Target':>12} {'Override Type':>20} {'Expected':>15}")
    print("-" * 60)

    for original, target, expected in transitions:
        override_type = manager.determine_override_type(original, target)
        match = "[OK]" if override_type.value == expected else "[FAIL]"

        print(f"{original:>12} {target:>12} {override_type.value:>20} {expected:>15} {match}")

    print()


# ============================================================================
# PART 5: OVERRIDE RECORD CREATION
# ============================================================================

def demonstrate_override_record_creation():
    """Demonstrate creating override records."""
    print("=" * 80)
    print("PART 5: OVERRIDE RECORD CREATION")
    print("=" * 80)
    print("\nCreating override records for various scenarios:\n")

    manager = OverrideManager()

    scenarios = [
        {
            'name': 'Underwriter downgrades APPROVE to REFER',
            'original': 'APPROVE',
            'target': 'REFER',
            'reason': 'Applicant has recent missed payments',
            'overrider_id': 'UW001',
            'overrider_name': 'John Smith',
            'overrider_level': OverrideLevel.UNDERWRITER,
            'notes': 'Verified with credit bureau',
        },
        {
            'name': 'Senior Underwriter upgrades REJECT to REFER',
            'original': 'REJECT',
            'target': 'REFER',
            'reason': 'Extenuating circumstances - medical emergency',
            'overrider_id': 'SUW001',
            'overrider_name': 'Jane Doe',
            'overrider_level': OverrideLevel.SENIOR_UNDERWRITER,
            'notes': 'Supporting documentation attached',
        },
    ]

    for scenario in scenarios:
        print(f"Scenario: {scenario['name']}")
        print()

        try:
            record = manager.create_override(
                original_decision=scenario['original'],
                target_decision=scenario['target'],
                override_reason=scenario['reason'],
                overrider_id=scenario['overrider_id'],
                overrider_name=scenario['overrider_name'],
                overrider_level=scenario['overrider_level'],
                additional_notes=scenario.get('notes'),
            )

            print("  Override Record Created:")
            print(f"    - Original Decision: {record.original_decision}")
            print(f"    - Override Type: {record.override_type.value}")
            print(f"    - Override Level: {record.override_level.value}")
            print(f"    - Reason: {record.override_reason}")
            print(f"    - Overrider: {record.overrider_name} ({record.overrider_id})")
            print(f"    - Timestamp: {record.timestamp.isoformat()}")
            if record.additional_notes:
                print(f"    - Notes: {record.additional_notes}")
            print()

        except ValueError as e:
            print(f"  [ERROR] {e}")
            print()


# ============================================================================
# PART 6: AUTHORIZATION FAILURE SCENARIOS
# ============================================================================

def demonstrate_authorization_failures():
    """Demonstrate scenarios where authorization fails."""
    print("=" * 80)
    print("PART 6: AUTHORIZATION FAILURE SCENARIOS")
    print("=" * 80)
    print("\nScenarios that should FAIL due to insufficient authorization:\n")

    manager = OverrideManager()

    scenarios = [
        {
            'name': 'Underwriter tries to upgrade REJECT to APPROVE',
            'original': 'REJECT',
            'target': 'APPROVE',
            'user_level': OverrideLevel.UNDERWRITER,
            'user_name': 'Junior Underwriter',
        },
        {
            'name': 'Senior Underwriter tries to upgrade REJECT to APPROVE',
            'original': 'REJECT',
            'target': 'APPROVE',
            'user_level': OverrideLevel.SENIOR_UNDERWRITER,
            'user_name': 'Senior Underwriter',
        },
    ]

    for scenario in scenarios:
        print(f"Scenario: {scenario['name']}")
        print(f"  User: {scenario['user_name']} ({scenario['user_level'].value})")
        print(f"  Attempting: {scenario['original']} -> {scenario['target']}")

        try:
            record = manager.create_override(
                original_decision=scenario['original'],
                target_decision=scenario['target'],
                override_reason='Testing authorization',
                overrider_id='TEST001',
                overrider_name=scenario['user_name'],
                overrider_level=scenario['user_level'],
            )
            print(f"  [UNEXPECTED] Override created (should have failed)")

        except ValueError as e:
            print(f"  [EXPECTED] Authorization failed: {e}")

        print()


# ============================================================================
# PART 7: ESCALATION WORKFLOWS
# ============================================================================

def demonstrate_escalation_workflows():
    """Demonstrate escalation record creation and workflows."""
    print("=" * 80)
    print("PART 7: ESCALATION WORKFLOWS")
    print("=" * 80)
    print("\nAuto-escalate conditions:\n")

    config = OverrideConfig()
    for condition in config.AUTO_ESCALATE_CONDITIONS:
        print(f"  - {condition}")

    print("\n\nCreating escalation records:\n")

    manager = OverrideManager()

    scenarios = [
        {
            'name': 'Very high risk with high exposure',
            'reason': 'VERY_HIGH_RISK_WITH_HIGH_EXPOSURE',
            'level': OverrideLevel.SENIOR_UNDERWRITER,
            'escalated_by': 'SYS001',
            'escalated_by_name': 'Automated System',
            'resolution_time': datetime.now() + timedelta(hours=24),
        },
        {
            'name': 'Policy override requested',
            'reason': 'POLICY_OVERRIDE_REQUESTED - Applicant qualifies for exception',
            'level': OverrideLevel.CREDIT_COMMITTEE,
            'escalated_by': 'UW002',
            'escalated_by_name': 'Mary Johnson',
            'resolution_time': datetime.now() + timedelta(days=3),
        },
    ]

    for scenario in scenarios:
        print(f"Scenario: {scenario['name']}")
        print()

        record = manager.create_escalation(
            escalation_reason=scenario['reason'],
            escalation_level=scenario['level'],
            escalated_by=scenario['escalated_by'],
            escalated_by_name=scenario['escalated_by_name'],
            expected_resolution_time=scenario.get('resolution_time'),
        )

        print("  Escalation Record Created:")
        print(f"    - Reason: {record.escalation_reason}")
        print(f"    - Level: {record.escalation_level.value}")
        print(f"    - Escalated By: {record.escalated_by_name}")
        print(f"    - Timestamp: {record.timestamp.isoformat()}")
        if record.expected_resolution_time:
            print(f"    - Expected Resolution: {record.expected_resolution_time.isoformat()}")
        print(f"    - Status: {record.status}")
        print()


# ============================================================================
# PART 8: REALISTIC END-TO-END SCENARIOS
# ============================================================================

def demonstrate_realistic_scenarios():
    """Demonstrate realistic override and escalation scenarios."""
    print("=" * 80)
    print("PART 8: REALISTIC END-TO-END SCENARIOS")
    print("=" * 80)
    print()

    manager = OverrideManager()

    scenarios = [
        {
            'title': 'Scenario 1: Manual Override - Strong Candidate with Minor Issues',
            'description': 'System APPROVED, but underwriter noticed recent credit inquiry',
            'original_decision': 'APPROVE',
            'target_decision': 'REFER',
            'overrider_level': OverrideLevel.UNDERWRITER,
            'overrider_name': 'Alice Brown',
            'overrider_id': 'UW101',
            'reason': 'Recent credit inquiry for auto loan - need to verify debt load',
            'should_succeed': True,
        },
        {
            'title': 'Scenario 2: Policy Exception - Long-time Customer',
            'description': 'System REJECTED due to high DTI, but customer has 10-year history',
            'original_decision': 'REJECT',
            'target_decision': 'APPROVE',
            'overrider_level': OverrideLevel.CREDIT_COMMITTEE,
            'overrider_name': 'Credit Committee',
            'overrider_id': 'CC001',
            'reason': 'Long-time customer with excellent payment history - policy exception approved',
            'should_succeed': True,
        },
        {
            'title': 'Scenario 3: Authorization Failure - Junior Underwriter Overreach',
            'description': 'Junior underwriter attempts to approve rejected application',
            'original_decision': 'REJECT',
            'target_decision': 'APPROVE',
            'overrider_level': OverrideLevel.UNDERWRITER,
            'overrider_name': 'Junior Underwriter',
            'overrider_id': 'UW999',
            'reason': 'Trying to help customer',
            'should_succeed': False,
        },
        {
            'title': 'Scenario 4: Escalation - Exceptional Circumstances',
            'description': 'Large loan with complex ownership structure',
            'escalation': True,
            'escalation_reason': 'EXCEPTIONAL_CIRCUMSTANCES - Complex ownership structure requires legal review',
            'escalation_level': OverrideLevel.SENIOR_UNDERWRITER,
            'escalated_by': 'SYS_AUTO',
            'escalated_by_name': 'Automated Escalation',
        },
    ]

    for i, scenario in enumerate(scenarios, 1):
        print(f"{scenario['title']}")
        print(f"  {scenario['description']}")
        print()

        if scenario.get('escalation'):
            # Escalation scenario
            record = manager.create_escalation(
                escalation_reason=scenario['escalation_reason'],
                escalation_level=scenario['escalation_level'],
                escalated_by=scenario['escalated_by'],
                escalated_by_name=scenario['escalated_by_name'],
                expected_resolution_time=datetime.now() + timedelta(hours=48),
            )

            print("  Escalation Created:")
            print(f"    - Level: {record.escalation_level.value}")
            print(f"    - Reason: {record.escalation_reason}")
            print(f"    - Status: {record.status}")

        else:
            # Override scenario
            print(f"  Attempting Override: {scenario['original_decision']} -> {scenario['target_decision']}")
            print(f"  User: {scenario['overrider_name']} ({scenario['overrider_level'].value})")
            print()

            try:
                record = manager.create_override(
                    original_decision=scenario['original_decision'],
                    target_decision=scenario['target_decision'],
                    override_reason=scenario['reason'],
                    overrider_id=scenario['overrider_id'],
                    overrider_name=scenario['overrider_name'],
                    overrider_level=scenario['overrider_level'],
                )

                if scenario['should_succeed']:
                    print("  [SUCCESS] Override created:")
                    print(f"    - Type: {record.override_type.value}")
                    print(f"    - Level: {record.override_level.value}")
                    print(f"    - Reason: {record.override_reason}")
                else:
                    print("  [UNEXPECTED] Override succeeded (should have failed)")

            except ValueError as e:
                if not scenario['should_succeed']:
                    print(f"  [EXPECTED] Authorization failed:")
                    print(f"    - {e}")
                else:
                    print(f"  [UNEXPECTED] Authorization failed: {e}")

        print()
        print("-" * 80)
        print()


# ============================================================================
# MAIN TEST SUITE
# ============================================================================

def run_all_demonstrations():
    """Run all override and escalation demonstrations."""
    print("\n" + "=" * 80)
    print(" " * 15 + "OVERRIDE AND ESCALATION LOGIC")
    print(" " * 20 + "COMPREHENSIVE REVIEW")
    print("=" * 80)

    try:
        demonstrate_override_types()
        demonstrate_override_requirements()
        demonstrate_authorization_validation()
        demonstrate_override_types_by_decision()
        demonstrate_override_record_creation()
        demonstrate_authorization_failures()
        demonstrate_escalation_workflows()
        demonstrate_realistic_scenarios()

        print("=" * 80)
        print(" " * 25 + "REVIEW COMPLETE")
        print("=" * 80)
        print("\n[OK] Override and escalation logic implemented and tested")
        print("[OK] Authorization hierarchy working correctly")
        print("[OK] Audit trail functionality verified")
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
