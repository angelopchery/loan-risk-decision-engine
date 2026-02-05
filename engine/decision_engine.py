"""
Credit Risk Decision Engine

Core orchestrator that processes loan applications through the complete
decision pipeline: Policy -> Model -> Risk Band -> Exposure Band ->
Confidence -> Decision Routing -> Override Support.

Author: Decision Systems Engineering
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime

from rules import PolicyResult, evaluate_policy
from model import RiskScoringModel, predict_pd, load_model
from engine.risk_bands import RiskBand, assign_risk_band_with_explanation
from engine.exposure_bands import ExposureBand, assign_exposure_band_with_explanation
from engine.confidence import ConfidenceBand, estimate_confidence_with_explanation
from engine.decision import DecisionType, DecisionResult, DecisionRouter
from engine.override import (
    OverrideRecord,
    EscalationRecord,
    OverrideManager,
    OverrideLevel,
)


# ============================================================================
# DECISION ENGINE RESULT
# ============================================================================

@dataclass
class DecisionEngineResult:
    """
    Complete result from the decision engine.

    Contains all intermediate and final outputs from the decision pipeline.
    """
    # Application metadata
    application_id: str
    timestamp: datetime = field(default_factory=datetime.now)

    # Policy results
    policy_result: Optional[PolicyResult] = None
    policy_passed: bool = False

    # Model results
    pd: Optional[float] = None
    risk_band: Optional[RiskBand] = None
    risk_band_explanation: Optional[dict] = None

    # Exposure assessment
    exposure_band: Optional[ExposureBand] = None
    exposure_band_explanation: Optional[dict] = None

    # Confidence assessment
    confidence: Optional[float] = None
    confidence_band: Optional[ConfidenceBand] = None
    confidence_explanation: Optional[dict] = None

    # Final decision
    final_decision: Optional[DecisionType] = None
    decision_result: Optional[DecisionResult] = None

    # Override/escalation
    override_record: Optional[OverrideRecord] = None
    escalation_record: Optional[EscalationRecord] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert decision engine result to dictionary."""
        return {
            'application_id': self.application_id,
            'timestamp': self.timestamp.isoformat(),
            'policy': {
                'passed': self.policy_passed,
                'decision': self.policy_result.decision if self.policy_result else None,
                'reason_codes': [rc.code for rc in self.policy_result.reason_codes] if self.policy_result and self.policy_result.reason_codes else [],
                'blocking_reason': self.policy_result.blocking_reason.code if self.policy_result and self.policy_result.blocking_reason else None,
                'refer_reasons': [rc.code for rc in self.policy_result.refer_reasons] if self.policy_result and self.policy_result.refer_reasons else [],
            },
            'model': {
                'pd': self.pd,
                'risk_band': self.risk_band.value if self.risk_band else None,
                'risk_band_explanation': self.risk_band_explanation,
            },
            'exposure': {
                'band': self.exposure_band.value if self.exposure_band else None,
                'explanation': self.exposure_band_explanation,
            },
            'confidence': {
                'score': self.confidence,
                'band': self.confidence_band.value if self.confidence_band else None,
                'explanation': self.confidence_explanation,
            },
            'decision': {
                'type': self.final_decision.value if self.final_decision else None,
                'result': self.decision_result.to_dict() if self.decision_result else None,
            },
            'overrides': {
                'override': self.override_record.to_dict() if self.override_record else None,
                'escalation': self.escalation_record.to_dict() if self.escalation_record else None,
            },
        }


# ============================================================================
# DECISION ENGINE
# ============================================================================

class DecisionEngine:
    """
    Core decision engine for credit risk assessment.

    Orchestrates the complete decision pipeline:
    1. Policy rule evaluation (hard constraints)
    2. Model-based PD prediction
    3. Risk band assignment
    4. Exposure band assignment
    5. Confidence estimation
    6. Decision routing
    7. Override/escalation support

    The engine is rule-first: policy REJECT decisions override all model-based decisions.
    """

    def __init__(
        self,
        model: Optional[RiskScoringModel] = None,
        decision_router: Optional[DecisionRouter] = None,
        override_manager: Optional[OverrideManager] = None,
    ):
        """
        Initialize the decision engine.

        Args:
            model: Pre-trained risk scoring model (optional, loads default if not provided)
            decision_router: Decision router instance (optional, uses default)
            override_manager: Override manager instance (optional, uses default)
        """
        self.model = model if model else load_model()
        self.decision_router = decision_router if decision_router else DecisionRouter()
        self.override_manager = override_manager if override_manager else OverrideManager()

    def process_application(self, application: Dict[str, Any]) -> DecisionEngineResult:
        """
        Process a loan application through the complete decision pipeline.

        Args:
            application: Dictionary containing application data

        Returns:
            DecisionEngineResult: Complete decision result with all intermediate outputs
        """
        application_id = application.get('application_id', 'unknown')
        result = DecisionEngineResult(application_id=application_id)

        # Step 1: Policy Rule Evaluation
        result.policy_result = evaluate_policy(application)
        result.policy_passed = result.policy_result.passed

        # If policy rejected with hard stop, return immediately
        if not result.policy_passed and result.policy_result.decision == "FAIL":
            result.final_decision = DecisionType.REJECT
            result.decision_result = self.decision_router.route_decision(
                policy_passed=False,
                policy_decision="REJECT",
                risk_band=RiskBand.VERY_LOW,  # Placeholder, not used for policy reject
                exposure_band=ExposureBand.VERY_LOW,
                confidence_band=ConfidenceBand.VERY_HIGH,
                pd=0.0,
                confidence=1.0,
            )
            return result

        # Step 2: Model-based PD Prediction
        if result.policy_passed:
            result.pd = predict_pd(application, self.model)
        else:
            # Policy REFER case - still score the application
            result.pd = predict_pd(application, self.model)

        # Step 3: Risk Band Assignment
        result.risk_band, result.risk_band_explanation = assign_risk_band_with_explanation(result.pd)

        # Step 4: Exposure Band Assignment
        loan_amount = application.get('loan_amount', 0)
        annual_income = application.get('annual_income', 1)
        result.exposure_band, result.exposure_band_explanation = assign_exposure_band_with_explanation(
            loan_amount,
            annual_income,
        )

        # Step 5: Confidence Estimation
        result.confidence, result.confidence_band, result.confidence_explanation = (
            estimate_confidence_with_explanation(result.pd)
        )

        # Step 6: Decision Routing
        policy_decision = result.policy_result.decision if not result.policy_passed else None
        result.decision_result = self.decision_router.route_decision(
            policy_passed=result.policy_passed,
            policy_decision=policy_decision,
            risk_band=result.risk_band,
            exposure_band=result.exposure_band,
            confidence_band=result.confidence_band,
            pd=result.pd,
            confidence=result.confidence,
        )
        result.final_decision = result.decision_result.decision

        return result

    def apply_override(
        self,
        result: DecisionEngineResult,
        target_decision: DecisionType,
        override_reason: str,
        overrider_id: str,
        overrider_name: str,
        overrider_level: OverrideLevel,
        additional_notes: Optional[str] = None,
        approval_reference: Optional[str] = None,
    ) -> DecisionEngineResult:
        """
        Apply a manual override to a decision result.

        Args:
            result: Original decision engine result
            target_decision: Target decision after override
            override_reason: Reason for the override
            overrider_id: ID of the person performing override
            overrider_name: Name of the person performing override
            overrider_level: Authorization level of the overrider
            additional_notes: Additional notes (optional)
            approval_reference: Reference to approval document (optional)

        Returns:
            DecisionEngineResult: Updated result with override applied

        Raises:
            ValueError: If authorization is insufficient
        """
        # Create override record
        result.override_record = self.override_manager.create_override(
            original_decision=result.final_decision.value,
            target_decision=target_decision.value,
            override_reason=override_reason,
            overrider_id=overrider_id,
            overrider_name=overrider_name,
            overrider_level=overrider_level,
            additional_notes=additional_notes,
            approval_reference=approval_reference,
        )

        # Update final decision
        original_decision = result.final_decision
        result.final_decision = target_decision

        # Update decision result
        result.decision_result.decision = target_decision
        result.decision_result.reason_codes = [
            f"OVERRIDE_FROM_{original_decision.value}",
            override_reason,
        ]

        return result

    def escalate(
        self,
        result: DecisionEngineResult,
        escalation_reason: str,
        escalation_level: OverrideLevel,
        escalated_by: str,
        escalated_by_name: str,
        expected_resolution_time: Optional[datetime] = None,
    ) -> DecisionEngineResult:
        """
        Escalate a decision result to a higher authority level.

        Args:
            result: Original decision engine result
            escalation_reason: Reason for escalation
            escalation_level: Level to escalate to
            escalated_by: ID of person initiating escalation
            escalated_by_name: Name of person initiating escalation
            expected_resolution_time: Expected resolution time (optional)

        Returns:
            DecisionEngineResult: Updated result with escalation applied
        """
        # Create escalation record
        result.escalation_record = self.override_manager.create_escalation(
            escalation_reason=escalation_reason,
            escalation_level=escalation_level,
            escalated_by=escalated_by,
            escalated_by_name=escalated_by_name,
            expected_resolution_time=expected_resolution_time,
        )

        # Update final decision to ESCALATE
        result.final_decision = DecisionType.ESCALATE
        result.decision_result.decision = DecisionType.ESCALATE
        result.decision_result.reason_codes = [
            f"ESCALATED_TO_{escalation_level.value}",
            escalation_reason,
        ]

        return result

    def batch_process_applications(
        self,
        applications: List[Dict[str, Any]]
    ) -> List[DecisionEngineResult]:
        """
        Process multiple applications in batch.

        Args:
            applications: List of application dictionaries

        Returns:
            List[DecisionEngineResult]: List of decision results
        """
        results = []
        for application in applications:
            result = self.process_application(application)
            results.append(result)
        return results


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

# Global default engine instance
_default_engine: Optional[DecisionEngine] = None


def get_default_engine() -> DecisionEngine:
    """
    Get or create the default decision engine instance.

    Returns:
        DecisionEngine: Default engine instance
    """
    global _default_engine
    if _default_engine is None:
        _default_engine = DecisionEngine()
    return _default_engine


def process_application(application: Dict[str, Any]) -> DecisionEngineResult:
    """
    Process a loan application using the default engine.

    Args:
        application: Dictionary containing application data

    Returns:
        DecisionEngineResult: Complete decision result
    """
    engine = get_default_engine()
    return engine.process_application(application)


def batch_process_applications(
    applications: List[Dict[str, Any]]
) -> List[DecisionEngineResult]:
    """
    Process multiple applications using the default engine.

    Args:
        applications: List of application dictionaries

    Returns:
        List[DecisionEngineResult]: List of decision results
    """
    engine = get_default_engine()
    return engine.batch_process_applications(applications)
