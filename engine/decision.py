"""
Final Decision Routing Module

Combines policy results, risk bands, exposure bands, and confidence
to route applications to final decisions: APPROVE, REFER, REJECT, ESCALATE.

Decision Matrix:
- Policy REJECT: Immediate REJECT (overrides all)
- Policy REFER: Continues to model-based decision
- High Risk + High Exposure: REFER or ESCALATE based on amount
- Low Risk + Low/Medium Exposure: APPROVE
- Low Confidence: REFER or ESCALATE (manual review)
- Medium Risk: REFER (case-by-case)

Author: Decision Systems Engineering
"""

from enum import Enum
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass

from engine.risk_bands import RiskBand
from engine.exposure_bands import ExposureBand
from engine.confidence import ConfidenceBand


# ============================================================================
# DECISION TYPES
# ============================================================================

class DecisionType(Enum):
    """Final decision types for loan applications."""
    APPROVE = "APPROVE"
    REFER = "REFER"
    REJECT = "REJECT"
    ESCALATE = "ESCALATE"


# ============================================================================
# DECISION CONFIGURATION
# ============================================================================

class DecisionConfig:
    """
    Configuration for decision routing logic.

    Defines thresholds and rules for mapping risk/exposure/confidence
    combinations to final decisions.
    """

    # Risk band thresholds for automatic approval
    # Only VERY_LOW and LOW risk bands are eligible for auto-approval
    AUTO_APPROVE_RISK_BANDS = [RiskBand.VERY_LOW, RiskBand.LOW]

    # Exposure band thresholds for automatic approval
    # VERY_LOW, LOW, and MEDIUM exposure are eligible for auto-approval
    AUTO_APPROVE_EXPOSURE_BANDS = [
        ExposureBand.VERY_LOW,
        ExposureBand.LOW,
        ExposureBand.MEDIUM
    ]

    # Confidence thresholds for automatic approval
    # HIGH and VERY_HIGH confidence required for auto-approval
    AUTO_APPROVE_CONFIDENCE_BANDS = [ConfidenceBand.HIGH, ConfidenceBand.VERY_HIGH]

    # Escalation thresholds
    # ESCALATE when: (1) VERY_HIGH risk + HIGH/VERY_HIGH exposure, OR
    #                (2) Any risk + VERY_HIGH exposure + low confidence
    ESCALATE_RISK_BANDS = [RiskBand.VERY_HIGH]
    ESCALATE_EXPOSURE_BANDS = [ExposureBand.HIGH, ExposureBand.VERY_HIGH]

    # Low confidence thresholds
    LOW_CONFIDENCE_BANDS = [ConfidenceBand.VERY_LOW, ConfidenceBand.LOW]

    # Decision descriptions
    DECISION_DESCRIPTIONS = {
        DecisionType.APPROVE: {
            'description': 'Application approved automatically',
            'next_steps': 'Proceed to underwriting and funding',
            'requires_review': False,
        },
        DecisionType.REFER: {
            'description': 'Application referred for manual review',
            'next_steps': 'Underwriter will review and make final decision',
            'requires_review': True,
        },
        DecisionType.REJECT: {
            'description': 'Application rejected',
            'next_steps': 'Notify applicant of rejection and reasons',
            'requires_review': False,
        },
        DecisionType.ESCALATE: {
            'description': 'Application escalated to senior underwriter',
            'next_steps': 'Senior underwriter will review and make final decision',
            'requires_review': True,
        },
    }


# ============================================================================
# DECISION RESULT
# ============================================================================

@dataclass
class DecisionResult:
    """
    Result of the decision routing process.

    Contains the final decision, reason codes, and intermediate scores.
    """
    decision: DecisionType
    reason_codes: List[str]
    policy_passed: bool
    policy_decision: Optional[str]
    risk_band: RiskBand
    exposure_band: ExposureBand
    confidence_band: ConfidenceBand
    pd: float
    confidence: float

    def to_dict(self) -> Dict[str, Any]:
        """Convert decision result to dictionary."""
        return {
            'decision': self.decision.value,
            'reason_codes': self.reason_codes,
            'policy_passed': self.policy_passed,
            'policy_decision': self.policy_decision,
            'risk_band': self.risk_band.value,
            'exposure_band': self.exposure_band.value,
            'confidence_band': self.confidence_band.value,
            'pd': self.pd,
            'confidence': self.confidence,
        }


# ============================================================================
# DECISION ROUTER
# ============================================================================

class DecisionRouter:
    """
    Routes applications to final decisions based on risk assessment.

    Decision Logic (in priority order):
    1. Policy REJECT -> REJECT (hard constraint)
    2. VERY_HIGH risk + HIGH/VERY_HIGH exposure -> ESCALATE
    3. VERY_HIGH risk -> REJECT
    4. HIGH risk + HIGH/VERY_HIGH exposure -> REFER
    5. HIGH risk -> REFER
    6. MEDIUM risk -> REFER
    7. Low confidence + HIGH/VERY_HIGH exposure -> REFER
    8. Low confidence + MEDIUM risk -> REFER
    9. Approvable risk + Approvable exposure + Approvable confidence -> APPROVE
    10. Otherwise -> REFER
    """

    def __init__(self, config: DecisionConfig = DecisionConfig()):
        """
        Initialize decision router.

        Args:
            config: Decision configuration (optional, uses defaults)
        """
        self.config = config

    def route_decision(
        self,
        policy_passed: bool,
        policy_decision: Optional[str],
        risk_band: RiskBand,
        exposure_band: ExposureBand,
        confidence_band: ConfidenceBand,
        pd: float,
        confidence: float
    ) -> DecisionResult:
        """
        Route application to final decision.

        Args:
            policy_passed: Whether policy rules passed
            policy_decision: Policy decision string if not passed
            risk_band: Assigned risk band
            exposure_band: Assigned exposure band
            confidence_band: Assigned confidence band
            pd: Probability of Default
            confidence: Confidence score

        Returns:
            DecisionResult: Final decision with reason codes
        """
        reason_codes = []

        # Rule 1: Policy REJECT -> Immediate REJECT
        if not policy_passed and policy_decision == "REJECT":
            return DecisionResult(
                decision=DecisionType.REJECT,
                reason_codes=["POLICY_REJECT"],
                policy_passed=policy_passed,
                policy_decision=policy_decision,
                risk_band=risk_band,
                exposure_band=exposure_band,
                confidence_band=confidence_band,
                pd=pd,
                confidence=confidence,
            )

        # Rule 2: VERY_HIGH risk + HIGH/VERY_HIGH exposure -> ESCALATE
        if (risk_band == RiskBand.VERY_HIGH and
            exposure_band in [ExposureBand.HIGH, ExposureBand.VERY_HIGH]):
            return DecisionResult(
                decision=DecisionType.ESCALATE,
                reason_codes=[
                    "VERY_HIGH_RISK",
                    f"HIGH_EXPOSURE_{exposure_band.value}",
                    "ESCALATE_TO_SENIOR_UNDERWRITER"
                ],
                policy_passed=policy_passed,
                policy_decision=policy_decision,
                risk_band=risk_band,
                exposure_band=exposure_band,
                confidence_band=confidence_band,
                pd=pd,
                confidence=confidence,
            )

        # Rule 3: VERY_HIGH risk -> REJECT
        if risk_band == RiskBand.VERY_HIGH:
            return DecisionResult(
                decision=DecisionType.REJECT,
                reason_codes=[
                    "VERY_HIGH_RISK",
                    f"PD_{pd:.4f}_EXCEEDS_THRESHOLD"
                ],
                policy_passed=policy_passed,
                policy_decision=policy_decision,
                risk_band=risk_band,
                exposure_band=exposure_band,
                confidence_band=confidence_band,
                pd=pd,
                confidence=confidence,
            )

        # Rule 4: HIGH risk + HIGH/VERY_HIGH exposure -> REFER
        if risk_band == RiskBand.HIGH and exposure_band in [ExposureBand.HIGH, ExposureBand.VERY_HIGH]:
            return DecisionResult(
                decision=DecisionType.REFER,
                reason_codes=[
                    "HIGH_RISK",
                    f"HIGH_EXPOSURE_{exposure_band.value}",
                    "MANUAL_REVIEW_REQUIRED"
                ],
                policy_passed=policy_passed,
                policy_decision=policy_decision,
                risk_band=risk_band,
                exposure_band=exposure_band,
                confidence_band=confidence_band,
                pd=pd,
                confidence=confidence,
            )

        # Rule 5: HIGH risk -> REFER
        if risk_band == RiskBand.HIGH:
            return DecisionResult(
                decision=DecisionType.REFER,
                reason_codes=[
                    "HIGH_RISK",
                    "MANUAL_REVIEW_REQUIRED"
                ],
                policy_passed=policy_passed,
                policy_decision=policy_decision,
                risk_band=risk_band,
                exposure_band=exposure_band,
                confidence_band=confidence_band,
                pd=pd,
                confidence=confidence,
            )

        # Rule 6: MEDIUM risk -> REFER
        if risk_band == RiskBand.MEDIUM:
            return DecisionResult(
                decision=DecisionType.REFER,
                reason_codes=[
                    "MEDIUM_RISK",
                    "CASE_BY_CASE_REVIEW"
                ],
                policy_passed=policy_passed,
                policy_decision=policy_decision,
                risk_band=risk_band,
                exposure_band=exposure_band,
                confidence_band=confidence_band,
                pd=pd,
                confidence=confidence,
            )

        # Rule 7: Low confidence + HIGH/VERY_HIGH exposure -> REFER
        if (confidence_band in self.config.LOW_CONFIDENCE_BANDS and
            exposure_band in [ExposureBand.HIGH, ExposureBand.VERY_HIGH]):
            return DecisionResult(
                decision=DecisionType.REFER,
                reason_codes=[
                    f"LOW_CONFIDENCE_{confidence_band.value}",
                    f"HIGH_EXPOSURE_{exposure_band.value}",
                    "MANUAL_REVIEW_REQUIRED"
                ],
                policy_passed=policy_passed,
                policy_decision=policy_decision,
                risk_band=risk_band,
                exposure_band=exposure_band,
                confidence_band=confidence_band,
                pd=pd,
                confidence=confidence,
            )

        # Rule 8: Low confidence + MEDIUM risk -> REFER
        if (confidence_band in self.config.LOW_CONFIDENCE_BANDS and
            risk_band == RiskBand.MEDIUM):
            return DecisionResult(
                decision=DecisionType.REFER,
                reason_codes=[
                    f"LOW_CONFIDENCE_{confidence_band.value}",
                    "MEDIUM_RISK",
                    "MANUAL_REVIEW_REQUIRED"
                ],
                policy_passed=policy_passed,
                policy_decision=policy_decision,
                risk_band=risk_band,
                exposure_band=exposure_band,
                confidence_band=confidence_band,
                pd=pd,
                confidence=confidence,
            )

        # Rule 9: Approvable on all dimensions -> APPROVE
        if (risk_band in self.config.AUTO_APPROVE_RISK_BANDS and
            exposure_band in self.config.AUTO_APPROVE_EXPOSURE_BANDS and
            confidence_band in self.config.AUTO_APPROVE_CONFIDENCE_BANDS):
            return DecisionResult(
                decision=DecisionType.APPROVE,
                reason_codes=[
                    f"LOW_RISK_{risk_band.value}",
                    f"ACCEPTABLE_EXPOSURE_{exposure_band.value}",
                    f"HIGH_CONFIDENCE_{confidence_band.value}",
                    "AUTO_APPROVED"
                ],
                policy_passed=policy_passed,
                policy_decision=policy_decision,
                risk_band=risk_band,
                exposure_band=exposure_band,
                confidence_band=confidence_band,
                pd=pd,
                confidence=confidence,
            )

        # Rule 10: Default -> REFER (conservative)
        return DecisionResult(
            decision=DecisionType.REFER,
            reason_codes=[
                "DEFAULT_CONSERVATIVE_ROUTING",
                "MANUAL_REVIEW_REQUIRED"
            ],
            policy_passed=policy_passed,
            policy_decision=policy_decision,
            risk_band=risk_band,
            exposure_band=exposure_band,
            confidence_band=confidence_band,
            pd=pd,
            confidence=confidence,
        )

    def get_decision_info(self, decision: DecisionType) -> dict:
        """
        Get detailed information about a decision type.

        Args:
            decision: The decision type to query

        Returns:
            dict: Decision description and next steps
        """
        return self.config.DECISION_DESCRIPTIONS.get(decision, {})


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

# Default instance for convenience
_default_router = DecisionRouter()


def route_decision(
    policy_passed: bool,
    policy_decision: Optional[str],
    risk_band: RiskBand,
    exposure_band: ExposureBand,
    confidence_band: ConfidenceBand,
    pd: float,
    confidence: float
) -> DecisionResult:
    """
    Route application to decision using default configuration.

    Args:
        policy_passed: Whether policy rules passed
        policy_decision: Policy decision string if not passed
        risk_band: Assigned risk band
        exposure_band: Assigned exposure band
        confidence_band: Assigned confidence band
        pd: Probability of Default
        confidence: Confidence score

    Returns:
        DecisionResult: Final decision with reason codes
    """
    return _default_router.route_decision(
        policy_passed=policy_passed,
        policy_decision=policy_decision,
        risk_band=risk_band,
        exposure_band=exposure_band,
        confidence_band=confidence_band,
        pd=pd,
        confidence=confidence,
    )
