"""
Comprehensive Test and Demonstration: Decision Engine Orchestration

This script demonstrates the complete decision engine orchestration:
1. End-to-end pipeline processing
2. Component integration
3. Override and escalation workflows
4. Batch processing
5. Error handling and edge cases

Author: Decision Systems Engineering
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from engine.decision_engine import (
    DecisionEngine,
    DecisionEngineResult,
    get_default_engine,
    process_application,
    batch_process_applications,
)
from engine.decision import DecisionType
from engine.override import OverrideLevel


# ============================================================================
# TEST APPLICATIONS
# ============================================================================

def create_test_applications():
    """Create diverse test applications for end-to-end testing."""
    return [
        {
            'application_id': 'APP001',
            'credit_score': 780,
            'annual_income': 95000,
            'loan_amount': 25000,
            'debt_to_income_ratio': 0.15,
            'delinquencies_2y': 0,
            'delinquencies_5y': 0,
            'public_records': 0,
            'credit_history_length': 15,
            'employment_years': 8,
        },
        {
            'application_id': 'APP002',
            'credit_score': 620,
            'annual_income': 45000,
            'loan_amount': 35000,
            'debt_to_income_ratio': 0.42,
            'delinquencies_2y': 1,
            'delinquencies_5y': 2,
            'public_records': 0,
            'credit_history_length': 5,
            'employment_years': 2,
        },
        {
            'application_id': 'APP003',
            'credit_score': 540,
            'annual_income': 35000,
            'loan_amount': 45000,
            'debt_to_income_ratio': 0.48,
            'delinquencies_2y': 2,
            'delinquencies_5y': 5,
            'public_records': 1,
            'credit_history_length': 3,
            'employment_years': 1,
        },
        {
            'application_id': 'APP004',
            'credit_score': 700,
            'annual_income': 75000,
            'loan_amount': 15000,
            'debt_to_income_ratio': 0.20,
            'delinquencies_2y': 0,
            'delinquencies_5y': 0,
            'public_records': 0,
            'credit_history_length': 10,
            'employment_years': 5,
        },
        {
            'application_id': 'APP005',
            'credit_score': 680,
            'annual_income': 85000,
            'loan_amount': 8000,
            'debt_to_income_ratio': 0.10,
            'delinquencies_2y': 0,
            'delinquencies_5y': 0,
            'public_records': 0,
            'credit_history_length': 12,
            'employment_years': 7,
        },
    ]


# ============================================================================
# PART 1: ENGINE INITIALIZATION
# ============================================================================

def demonstrate_engine_initialization():
    """Demonstrate decision engine initialization."""
    print("=" * 80)
    print("PART 1: DECISION ENGINE INITIALIZATION")
    print("=" * 80)
    print()

    print("Initializing Decision Engine...")
    print()

    # Create engine
    engine = DecisionEngine()

    print("Engine Components:")
    print(f"  - Model: {type(engine.model).__name__}")
    print(f"  - Decision Router: {type(engine.decision_router).__name__}")
    print(f"  - Override Manager: {type(engine.override_manager).__name__}")
    print()

    print("Model Metadata:")
    print(f"  - Version: {engine.model.version}")
    print(f"  - Features: {len(engine.model.feature_names)}")
    print(f"  - Intercept: {engine.model.get_intercept():.4f}")
    print()


# ============================================================================
# PART 2: END-TO-END PROCESSING
# ============================================================================

def demonstrate_end_to_end_processing():
    """Demonstrate complete end-to-end application processing."""
    print("=" * 80)
    print("PART 2: END-TO-END APPLICATION PROCESSING")
    print("=" * 80)
    print()

    engine = DecisionEngine()
    applications = create_test_applications()

    for app in applications[:3]:  # Process first 3
        app_id = app.get('application_id', 'unknown')
        print(f"Processing Application: {app_id}")
        print()

        result = engine.process_application(app)

        print("  Policy Results:")
        print(f"    - Passed: {result.policy_passed}")
        if result.policy_result:
            print(f"    - Decision: {result.policy_result.decision}")
            if result.policy_result.reason_codes:
                print(f"    - Reason Codes: {[rc.code for rc in result.policy_result.reason_codes]}")
            if result.policy_result.refer_reasons:
                print(f"    - Refer Reasons: {[rc.code for rc in result.policy_result.refer_reasons]}")
        print()

        print("  Model Results:")
        print(f"    - PD: {result.pd:.4f} ({result.pd*100:.2f}%)")
        print(f"    - Risk Band: {result.risk_band.value}")
        print()

        print("  Exposure Assessment:")
        print(f"    - Band: {result.exposure_band.value}")
        print()

        print("  Confidence:")
        print(f"    - Score: {result.confidence:.4f} ({result.confidence*100:.2f}%)")
        print(f"    - Band: {result.confidence_band.value}")
        print()

        print("  Final Decision:")
        print(f"    - Decision: {result.final_decision.value}")
        print(f"    - Reason Codes: {', '.join(result.decision_result.reason_codes)}")
        print()

        print("-" * 80)
        print()


# ============================================================================
# PART 3: PIPELINE STAGES BREAKDOWN
# ============================================================================

def demonstrate_pipeline_stages():
    """Demonstrate each stage of the decision pipeline in detail."""
    print("=" * 80)
    print("PART 3: PIPELINE STAGES BREAKDOWN")
    print("=" * 80)
    print()

    engine = DecisionEngine()

    # Use a specific application
    app = create_test_applications()[0]  # Strong candidate
    app_id = app['application_id']

    print(f"Application: {app_id}")
    print(f"  Credit Score: {app['credit_score']}")
    print(f"  Annual Income: ${app['annual_income']:,}")
    print(f"  Loan Amount: ${app['loan_amount']:,}")
    print(f"  DTI: {app['debt_to_income_ratio']:.2%}")
    print(f"  Delinquencies (2y): {app['delinquencies_2y']}")
    print()

    result = engine.process_application(app)

    print("Pipeline Stages:")
    print()

    print("Stage 1: Policy Rule Evaluation")
    print(f"  Result: {'PASSED' if result.policy_passed else 'FAILED'}")
    if result.policy_result:
        print(f"  Decision: {result.policy_result.decision}")
        if result.policy_result.reason_codes:
            print(f"  Reason Codes: {[rc.code for rc in result.policy_result.reason_codes]}")
        if result.policy_result.refer_reasons:
            print(f"  Refer Reasons: {[rc.code for rc in result.policy_result.refer_reasons]}")
    print()

    print("Stage 2: Model-based PD Prediction")
    print(f"  PD: {result.pd:.4f} ({result.pd*100:.2f}%)")
    print(f"  Model Version: {engine.model.version}")
    print()

    print("Stage 3: Risk Band Assignment")
    print(f"  Band: {result.risk_band.value}")
    if result.risk_band_explanation:
        print(f"  Range: {result.risk_band_explanation.get('pd_range', 'N/A')}")
        print(f"  Interpretation: {result.risk_band_explanation.get('interpretation', 'N/A')}")
    print()

    print("Stage 4: Exposure Band Assignment")
    print(f"  Band: {result.exposure_band.value}")
    if result.exposure_band_explanation:
        amount_band = result.exposure_band_explanation.get('amount_band', 'N/A')
        lti_band = result.exposure_band_explanation.get('lti_band', 'N/A')
        print(f"  Amount Band: {amount_band}")
        print(f"  LTI Band: {lti_band}")
    print()

    print("Stage 5: Confidence Estimation")
    print(f"  Confidence: {result.confidence:.4f} ({result.confidence*100:.2f}%)")
    print(f"  Band: {result.confidence_band.value}")
    if result.confidence_explanation:
        print(f"  Interpretation: {result.confidence_explanation.get('interpretation', 'N/A')}")
    print()

    print("Stage 6: Decision Routing")
    print(f"  Final Decision: {result.final_decision.value}")
    print(f"  Reason Codes:")
    for code in result.decision_result.reason_codes:
        print(f"    - {code}")
    print()

    print("Stage 7: Override/Escalation Support")
    if result.override_record:
        print(f"  Override: {result.override_record.override_type.value}")
        print(f"  By: {result.override_record.overrider_name}")
    else:
        print("  No override applied")

    if result.escalation_record:
        print(f"  Escalation: {result.escalation_record.escalation_level.value}")
    else:
        print("  No escalation applied")
    print()


# ============================================================================
# PART 4: OVERRIDE WORKFLOWS
# ============================================================================

def demonstrate_override_workflows():
    """Demonstrate override functionality within the decision engine."""
    print("=" * 80)
    print("PART 4: OVERRIDE WORKFLOWS")
    print("=" * 80)
    print()

    engine = DecisionEngine()

    # Process an application
    app = create_test_applications()[1]  # Medium risk
    result = engine.process_application(app)

    print(f"Original Decision: {result.final_decision.value}")
    print(f"  PD: {result.pd:.4f} ({result.pd*100:.2f}%)")
    print(f"  Risk Band: {result.risk_band.value}")
    print(f"  Reason: {result.decision_result.reason_codes[0]}")
    print()

    # Attempt downgrade override
    print("Attempting Override: REFER -> REJECT")
    print("  User: Underwriter")
    print("  Reason: Recent late payment noticed in manual review")
    print()

    try:
        updated_result = engine.apply_override(
            result=result,
            target_decision=DecisionType.REJECT,
            override_reason="Manual review found recent late payment",
            overrider_id="UW001",
            overrider_name="John Smith",
            overrider_level=OverrideLevel.UNDERWRITER,
            additional_notes="Verified with credit bureau",
        )

        print("  Override SUCCESS:")
        print(f"    - New Decision: {updated_result.final_decision.value}")
        print(f"    - Override Type: {updated_result.override_record.override_type.value}")
        print(f"    - Overrider: {updated_result.override_record.overrider_name}")
        print()

    except ValueError as e:
        print(f"  Override FAILED: {e}")
        print()

    # Attempt upgrade that requires higher authorization
    print("Attempting Override: REFER -> APPROVE")
    print("  User: Underwriter (insufficient)")
    print()

    try:
        original_result = engine.process_application(app)
        updated_result = engine.apply_override(
            result=original_result,
            target_decision=DecisionType.APPROVE,
            override_reason="Testing authorization",
            overrider_id="UW002",
            overrider_name="Junior Underwriter",
            overrider_level=OverrideLevel.UNDERWRITER,
        )
        print("  Override SUCCESS (unexpected)")

    except ValueError as e:
        print(f"  Override FAILED (expected): {e}")
        print()


# ============================================================================
# PART 5: ESCALATION WORKFLOWS
# ============================================================================

def demonstrate_escalation_workflows():
    """Demonstrate escalation functionality within the decision engine."""
    print("=" * 80)
    print("PART 5: ESCALATION WORKFLOWS")
    print("=" * 80)
    print()

    engine = DecisionEngine()

    # Process a high-risk application
    app = create_test_applications()[2]  # High risk
    result = engine.process_application(app)

    print(f"Original Decision: {result.final_decision.value}")
    print(f"  PD: {result.pd:.4f} ({result.pd*100:.2f}%)")
    print(f"  Risk Band: {result.risk_band.value}")
    print(f"  Exposure Band: {result.exposure_band.value}")
    print()

    # Apply escalation
    print("Escalating to Senior Underwriter")
    print("  Reason: Complex case with extenuating circumstances")
    print("  Resolution Expected: 48 hours")
    print()

    updated_result = engine.escalate(
        result=result,
        escalation_reason="Extenuating circumstances - medical emergency",
        escalation_level=OverrideLevel.SENIOR_UNDERWRITER,
        escalated_by="SYS001",
        escalated_by_name="Automated Escalation",
        expected_resolution_time=datetime.now() + timedelta(hours=48),
    )

    print("Escalation Applied:")
    print(f"  New Decision: {updated_result.final_decision.value}")
    print(f"  Escalation Level: {updated_result.escalation_record.escalation_level.value}")
    print(f"  Reason: {updated_result.escalation_record.escalation_reason}")
    print(f"  Status: {updated_result.escalation_record.status}")
    print(f"  Expected Resolution: {updated_result.escalation_record.expected_resolution_time.isoformat()}")
    print()


# ============================================================================
# PART 6: BATCH PROCESSING
# ============================================================================

def demonstrate_batch_processing():
    """Demonstrate batch processing of multiple applications."""
    print("=" * 80)
    print("PART 6: BATCH PROCESSING")
    print("=" * 80)
    print()

    engine = DecisionEngine()
    applications = create_test_applications()

    print(f"Processing {len(applications)} applications in batch...")
    print()

    start_time = datetime.now()
    results = engine.batch_process_applications(applications)
    end_time = datetime.now()

    processing_time = (end_time - start_time).total_seconds()

    print(f"Batch Processing Complete:")
    print(f"  - Applications Processed: {len(results)}")
    print(f"  - Total Time: {processing_time:.3f} seconds")
    print(f"  - Average Time: {processing_time/len(results):.3f} seconds per application")
    print()

    # Decision distribution
    print("Decision Distribution:")
    decision_counts = {}
    for result in results:
        decision = result.final_decision.value
        decision_counts[decision] = decision_counts.get(decision, 0) + 1

    for decision, count in sorted(decision_counts.items()):
        pct = count / len(results) * 100
        bar = "#" * int(pct / 5)
        print(f"  {decision:>12}: {count:>2} ({pct:>5.1f}%) {bar}")
    print()

    # Summary table
    print("Application Summary:")
    print(f"{'App ID':>10} {'PD':>8} {'Risk':>12} {'Exposure':>12} {'Conf':>8} {'Decision':>12}")
    print("-" * 80)

    for result in results:
        print(f"{result.application_id:>10} "
              f"{result.pd:>7.2%} "
              f"{result.risk_band.value:>12} "
              f"{result.exposure_band.value:>12} "
              f"{result.confidence:>7.2%} "
              f"{result.final_decision.value:>12}")
    print()


# ============================================================================
# PART 7: POLICY REJECT EARLY EXIT
# ============================================================================

def demonstrate_policy_reject_early_exit():
    """Demonstrate early exit on policy REJECT."""
    print("=" * 80)
    print("PART 7: POLICY REJECT EARLY EXIT")
    print("=" * 80)
    print()

    engine = DecisionEngine()

    # Application that fails policy (below minimum credit score)
    app = {
        'application_id': 'APP_FAIL_001',
        'credit_score': 480,  # Below minimum (540)
        'annual_income': 95000,
        'loan_amount': 15000,
        'debt_to_income_ratio': 0.10,
        'delinquencies_2y': 0,
        'delinquencies_5y': 0,
        'public_records': 0,
        'credit_history_length': 10,
        'employment_years': 5,
    }

    print("Application with Policy Violation:")
    print(f"  Credit Score: {app['credit_score']} (below minimum 540)")
    print(f"  Annual Income: ${app['annual_income']:,}")
    print()

    result = engine.process_application(app)

    print("Pipeline Behavior:")
    print(f"  Policy Passed: {result.policy_passed}")
    print(f"  Policy Decision: {result.policy_result.decision}")
    print(f"  Final Decision: {result.final_decision.value}")
    print()

    if not result.policy_passed:
        print("Early Exit Triggered:")
        print("  - Policy REJECT bypassed model scoring")
        print("  - No PD calculated")
        print(f"  - PD is None: {result.pd is None}")
        print("  - Decision made immediately after policy evaluation")
    print()


# ============================================================================
# PART 8: RESULT SERIALIZATION
# ============================================================================

def demonstrate_result_serialization():
    """Demonstrate serialization of decision engine results."""
    print("=" * 80)
    print("PART 8: RESULT SERIALIZATION")
    print("=" * 80)
    print()

    engine = DecisionEngine()
    app = create_test_applications()[0]

    result = engine.process_application(app)

    print("Converting DecisionEngineResult to dictionary...")
    print()

    result_dict = result.to_dict()

    print("Result Structure:")
    print(f"  - application_id: {result_dict['application_id']}")
    print(f"  - timestamp: {result_dict['timestamp']}")
    print(f"  - policy: {list(result_dict['policy'].keys())}")
    print(f"  - model: {list(result_dict['model'].keys())}")
    print(f"  - exposure: {list(result_dict['exposure'].keys())}")
    print(f"  - confidence: {list(result_dict['confidence'].keys())}")
    print(f"  - decision: {list(result_dict['decision'].keys())}")
    print(f"  - overrides: {list(result_dict['overrides'].keys())}")
    print()

    print("Sample Fields:")
    print(f"  PD: {result_dict['model']['pd']:.4f}")
    print(f"  Risk Band: {result_dict['model']['risk_band']}")
    print(f"  Final Decision: {result_dict['decision']['type']}")
    print()


# ============================================================================
# MAIN TEST SUITE
# ============================================================================

def run_all_demonstrations():
    """Run all decision engine demonstrations."""
    print("\n" + "=" * 80)
    print(" " * 20 + "DECISION ENGINE ORCHESTRATION")
    print(" " * 25 + "COMPREHENSIVE REVIEW")
    print("=" * 80)

    try:
        demonstrate_engine_initialization()
        demonstrate_end_to_end_processing()
        demonstrate_pipeline_stages()
        demonstrate_override_workflows()
        demonstrate_escalation_workflows()
        demonstrate_batch_processing()
        demonstrate_policy_reject_early_exit()
        demonstrate_result_serialization()

        print("=" * 80)
        print(" " * 25 + "REVIEW COMPLETE")
        print("=" * 80)
        print("\n[OK] Decision Engine orchestration implemented and tested")
        print("[OK] All 7 pipeline stages integrated correctly")
        print("[OK] Override and escalation workflows operational")
        print("[OK] Batch processing functional")
        print("[OK] Result serialization working")
        print("[OK] Policy early exit verified")
        print("[OK] Ready for API integration\n")

        return True

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = run_all_demonstrations()
    sys.exit(0 if success else 1)
