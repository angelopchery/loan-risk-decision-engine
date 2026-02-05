"""
Policy Rules Module

Implements hard constraint policy rules for loan eligibility.

These rules are evaluated BEFORE any model-based scoring.
A failing REJECT rule immediately stops evaluation and returns a rejection.
REFER rules are collected for downstream consideration but don't stop evaluation.

Rule Evaluation Order:
    1. PR-001: Minimum Credit Score
    2. PR-002: Maximum Debt-to-Income Ratio
    3. PR-009: Zero Income (moved earlier per review)
    4. PR-003: Severe Recent Delinquency (2y)
    5. PR-004: Severe Historical Delinquency (5y)
    6. PR-005: Public Records Limit
    7. PR-006: Employment Stability (New Job + High Exposure)
    8. PR-007: Employment Stability (Unemployed/Low Income)
    9. PR-008: Thin File with High Exposure

Author: Decision Systems Engineering
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel

from .reason_codes import PolicyReasonCode, REJECT_REASON_CODES, REFER_REASON_CODES


# ============================================================================
# POLICY CONFIGURATION
# ============================================================================

class PolicyConfig:
    """
    Policy rule thresholds.

    All thresholds are configurable for governance and tuning.
    """

    # Credit Score Rules
    MIN_CREDIT_SCORE: int = 540  # Raised from 500 per review

    # Debt-to-Income Rules
    MAX_DEBT_TO_INCOME_RATIO: float = 0.50

    # Delinquency Rules
    MAX_DELIQUENCIES_2Y: int = 3
    MAX_DELIQUENCIES_5Y: int = 6

    # Public Records Rules
    MAX_PUBLIC_RECORDS: int = 2

    # Employment Rules
    MIN_EMPLOYMENT_YEARS_FOR_HIGH_LOAN: float = 0.5
    HIGH_LOAN_THRESHOLD_NEW_EMPLOYMENT: float = 15000
    MIN_INCOME_UNSTABLE_EMPLOYMENT: float = 25000

    # Credit History Rules
    MIN_CREDIT_HISTORY_YEARS: float = 2.0
    HIGH_LOAN_THRESHOLD_THIN_FILE: float = 25000

    # Income Rules
    MIN_ANNUAL_INCOME: float = 15000


# ============================================================================
# POLICY RESULT MODEL
# ============================================================================

class PolicyResult(BaseModel):
    """
    Result of policy rule evaluation.

    Attributes:
        passed: True if all REJECT rules passed
        decision: Overall policy decision (PASS/FAIL/REFER)
        reason_codes: All triggered policy reason codes
        blocking_reason: The REJECT reason that caused failure (if any)
        refer_reasons: All REFER reason codes that triggered
    """

    passed: bool
    decision: str  # "PASS" | "FAIL" | "REFER"
    reason_codes: List[PolicyReasonCode] = []
    blocking_reason: Optional[PolicyReasonCode] = None
    refer_reasons: List[PolicyReasonCode] = []


# ============================================================================
# POLICY RULES
# ============================================================================

class PolicyRules:
    """
    Policy rule evaluator.

    Each rule is a pure function that evaluates a single policy constraint.
    Rules are evaluated in sequence; the first failing REJECT rule stops evaluation.
    """

    def __init__(self, config: Optional[PolicyConfig] = None):
        """
        Initialize policy rules evaluator.

        Args:
            config: Optional policy configuration. Uses defaults if not provided.
        """
        self.config = config or PolicyConfig()

    # ---------------------------------------------------------------------
    # INDIVIDUAL POLICY RULES
    # ---------------------------------------------------------------------

    def _rule_min_credit_score(self, application: Dict[str, Any]) -> Optional[PolicyReasonCode]:
        """
        PR-001: Minimum Credit Score

        Reject if credit score is below the minimum threshold.
        This is a fundamental eligibility requirement.

        Threshold: credit_score < MIN_CREDIT_SCORE (540)

        Returns:
            POLICY_MIN_CREDIT_SCORE if rule triggers, None otherwise
        """
        if application['credit_score'] < self.config.MIN_CREDIT_SCORE:
            return PolicyReasonCode.MIN_CREDIT_SCORE
        return None

    def _rule_max_debt_to_income(self, application: Dict[str, Any]) -> Optional[PolicyReasonCode]:
        """
        PR-002: Maximum Debt-to-Income Ratio

        Reject if DTI exceeds the maximum threshold.
        High DTI indicates the applicant is over-leveraged.

        Threshold: debt_to_income_ratio > MAX_DEBT_TO_INCOME_RATIO (0.50)

        Returns:
            POLICY_MAX_DEBT_TO_INCOME if rule triggers, None otherwise
        """
        if application['debt_to_income_ratio'] > self.config.MAX_DEBT_TO_INCOME_RATIO:
            return PolicyReasonCode.MAX_DEBT_TO_INCOME
        return None

    def _rule_zero_income(self, application: Dict[str, Any]) -> Optional[PolicyReasonCode]:
        """
        PR-009: Zero Income (moved earlier per review)

        Reject if annual income is below minimum threshold.
        Moved before delinquency checks to fail fast on fundamental ineligibility.

        Threshold: annual_income < MIN_ANNUAL_INCOME (15000)

        Returns:
            POLICY_INSUFFICIENT_INCOME if rule triggers, None otherwise
        """
        if application['annual_income'] < self.config.MIN_ANNUAL_INCOME:
            return PolicyReasonCode.INSUFFICIENT_INCOME
        return None

    def _rule_severe_delinquency_2y(self, application: Dict[str, Any]) -> Optional[PolicyReasonCode]:
        """
        PR-003: Severe Recent Delinquency

        Reject if there are severe delinquencies in the past 2 years.
        Recent delinquencies are strong predictors of default.

        Threshold: delinquencies_2y >= MAX_DELIQUENCIES_2Y (3)

        Note: If this rule triggers, PR-004 (5y delinquency) does not need
        to be evaluated, as this is the more severe and recent signal.

        Returns:
            POLICY_SEVERE_DELINQUENCY_2Y if rule triggers, None otherwise
        """
        if application['delinquencies_2y'] >= self.config.MAX_DELIQUENCIES_2Y:
            return PolicyReasonCode.SEVERE_DELINQUENCY_2Y
        return None

    def _rule_severe_delinquency_5y(self, application: Dict[str, Any]) -> Optional[PolicyReasonCode]:
        """
        PR-004: Severe Historical Delinquency

        Reject if there are severe delinquencies in the past 5 years.
        Historical delinquencies indicate chronic credit issues.

        Threshold: delinquencies_5y >= MAX_DELIQUENCIES_5Y (6)

        Note: Only evaluated if PR-003 (2y delinquency) did not trigger.
        This avoids redundant reasoning for applicants with recent severe delinquencies.

        Returns:
            POLICY_SEVERE_DELINQUENCY_5Y if rule triggers, None otherwise
        """
        if application['delinquencies_5y'] >= self.config.MAX_DELIQUENCIES_5Y:
            return PolicyReasonCode.SEVERE_DELINQUENCY_5Y
        return None

    def _rule_public_records(self, application: Dict[str, Any]) -> Optional[PolicyReasonCode]:
        """
        PR-005: Public Records Limit

        Reject if there are too many public records (bankruptcies, liens, judgments).
        Public records indicate severe credit events.

        Threshold: public_records >= MAX_PUBLIC_RECORDS (2)

        Returns:
            POLICY_PUBLIC_RECORDS if rule triggers, None otherwise
        """
        if application['public_records'] >= self.config.MAX_PUBLIC_RECORDS:
            return PolicyReasonCode.PUBLIC_RECORDS
        return None

    def _rule_new_employment_high_exposure(self, application: Dict[str, Any]) -> Optional[PolicyReasonCode]:
        """
        PR-006: Employment Stability (New Job + High Exposure)

        REFER if applicant has a new job AND is requesting a high loan amount.
        This combination represents elevated risk that warrants manual review.

        Threshold:
            employment_years < MIN_EMPLOYMENT_YEARS_FOR_HIGH_LOAN (0.5)
            AND loan_amount > HIGH_LOAN_THRESHOLD_NEW_EMPLOYMENT (15000)

        Returns:
            POLICY_NEW_EMPLOYMENT_HIGH_EXPOSURE if rule triggers, None otherwise
        """
        if (application['employment_years'] < self.config.MIN_EMPLOYMENT_YEARS_FOR_HIGH_LOAN and
            application['loan_amount'] > self.config.HIGH_LOAN_THRESHOLD_NEW_EMPLOYMENT):
            return PolicyReasonCode.NEW_EMPLOYMENT_HIGH_EXPOSURE
        return None

    def _rule_unstable_employment(self, application: Dict[str, Any]) -> Optional[PolicyReasonCode]:
        """
        PR-007: Employment Stability (Unstable Employment)

        Reject if applicant has unstable employment with very low income.
        This indicates inability to service the debt.

        Threshold:
            employment_years == 0 AND annual_income < MIN_INCOME_UNSTABLE_EMPLOYMENT (25000)

        Returns:
            POLICY_UNSTABLE_EMPLOYMENT if rule triggers, None otherwise
        """
        if (application['employment_years'] == 0 and
            application['annual_income'] < self.config.MIN_INCOME_UNSTABLE_EMPLOYMENT):
            return PolicyReasonCode.UNSTABLE_EMPLOYMENT
        return None

    def _rule_thin_file_high_exposure(self, application: Dict[str, Any]) -> Optional[PolicyReasonCode]:
        """
        PR-008: Thin File with High Exposure

        REFER if applicant has thin credit history AND is requesting a high loan amount.
        Limited credit history increases uncertainty for large exposures.

        Threshold:
            credit_history_length < MIN_CREDIT_HISTORY_YEARS (2.0)
            AND loan_amount > HIGH_LOAN_THRESHOLD_THIN_FILE (25000)

        Returns:
            POLICY_THIN_FILE_HIGH_EXPOSURE if rule triggers, None otherwise
        """
        if (application['credit_history_length'] < self.config.MIN_CREDIT_HISTORY_YEARS and
            application['loan_amount'] > self.config.HIGH_LOAN_THRESHOLD_THIN_FILE):
            return PolicyReasonCode.THIN_FILE_HIGH_EXPOSURE
        return None

    # ---------------------------------------------------------------------
    # MAIN EVALUATION FUNCTION
    # ---------------------------------------------------------------------

    def evaluate(self, application: Dict[str, Any]) -> PolicyResult:
        """
        Evaluate all policy rules against the application.

        Rules are evaluated in sequence. The first failing REJECT rule stops
        evaluation and returns an immediate FAIL. REFER rules are collected
        for downstream consideration but don't stop evaluation.

        Args:
            application: Dictionary containing loan application data

        Returns:
            PolicyResult with the outcome of policy evaluation
        """
        triggered_reason_codes: List[PolicyReasonCode] = []
        refer_reasons: List[PolicyReasonCode] = []

        # Helper to process rule result
        def process_rule(reason_code: Optional[PolicyReasonCode], is_refer: bool = False):
            if reason_code is None:
                return True  # Continue evaluation

            triggered_reason_codes.append(reason_code)

            if is_refer:
                refer_reasons.append(reason_code)
                return True  # Continue evaluation
            else:
                # REJECT rule triggered - stop evaluation
                return False

        # Evaluate rules in sequence

        # PR-001: Minimum Credit Score (REJECT)
        if not process_rule(self._rule_min_credit_score(application)):
            return PolicyResult(
                passed=False,
                decision="FAIL",
                reason_codes=[PolicyReasonCode.MIN_CREDIT_SCORE],
                blocking_reason=PolicyReasonCode.MIN_CREDIT_SCORE
            )

        # PR-002: Maximum DTI (REJECT)
        if not process_rule(self._rule_max_debt_to_income(application)):
            return PolicyResult(
                passed=False,
                decision="FAIL",
                reason_codes=[PolicyReasonCode.MAX_DEBT_TO_INCOME],
                blocking_reason=PolicyReasonCode.MAX_DEBT_TO_INCOME
            )

        # PR-009: Zero Income (REJECT) - moved earlier
        if not process_rule(self._rule_zero_income(application)):
            return PolicyResult(
                passed=False,
                decision="FAIL",
                reason_codes=[PolicyReasonCode.INSUFFICIENT_INCOME],
                blocking_reason=PolicyReasonCode.INSUFFICIENT_INCOME
            )

        # PR-003: Severe Recent Delinquency (REJECT)
        result_2y = self._rule_severe_delinquency_2y(application)
        if result_2y is not None:
            # PR-003 triggered - skip PR-004 to avoid redundant reasoning
            return PolicyResult(
                passed=False,
                decision="FAIL",
                reason_codes=[result_2y],
                blocking_reason=result_2y
            )

        # PR-004: Severe Historical Delinquency (REJECT)
        # Only evaluated if PR-003 did not trigger
        if not process_rule(self._rule_severe_delinquency_5y(application)):
            return PolicyResult(
                passed=False,
                decision="FAIL",
                reason_codes=[PolicyReasonCode.SEVERE_DELINQUENCY_5Y],
                blocking_reason=PolicyReasonCode.SEVERE_DELINQUENCY_5Y
            )

        # PR-005: Public Records (REJECT)
        if not process_rule(self._rule_public_records(application)):
            return PolicyResult(
                passed=False,
                decision="FAIL",
                reason_codes=[PolicyReasonCode.PUBLIC_RECORDS],
                blocking_reason=PolicyReasonCode.PUBLIC_RECORDS
            )

        # PR-006: New Employment + High Exposure (REFER)
        process_rule(self._rule_new_employment_high_exposure(application), is_refer=True)

        # PR-007: Unstable Employment (REJECT)
        if not process_rule(self._rule_unstable_employment(application)):
            return PolicyResult(
                passed=False,
                decision="FAIL",
                reason_codes=[PolicyReasonCode.UNSTABLE_EMPLOYMENT],
                blocking_reason=PolicyReasonCode.UNSTABLE_EMPLOYMENT
            )

        # PR-008: Thin File + High Exposure (REFER)
        process_rule(self._rule_thin_file_high_exposure(application), is_refer=True)

        # All REJECT rules passed
        if refer_reasons:
            # Has REFER reasons - continue to downstream scoring
            return PolicyResult(
                passed=True,
                decision="REFER",
                reason_codes=triggered_reason_codes,
                refer_reasons=refer_reasons
            )

        # Clean pass - no rules triggered
        return PolicyResult(
            passed=True,
            decision="PASS",
            reason_codes=[],
            refer_reasons=[]
        )


# ============================================================================
# PUBLIC API
# ============================================================================

def evaluate_policy(application: Dict[str, Any], config: Optional[PolicyConfig] = None) -> PolicyResult:
    """
    Evaluate policy rules against a loan application.

    This is the main entry point for policy rule evaluation.
    Data validation should be performed BEFORE calling this function.

    Args:
        application: Dictionary containing loan application data
        config: Optional policy configuration

    Returns:
        PolicyResult with the outcome of policy evaluation

    Example:
        >>> application = {
        ...     'credit_score': 720,
        ...     'debt_to_income_ratio': 0.35,
        ...     'annual_income': 85000,
        ...     # ... other fields
        ... }
        >>> result = evaluate_policy(application)
        >>> result.decision
        'PASS'
    """
    evaluator = PolicyRules(config)
    return evaluator.evaluate(application)
