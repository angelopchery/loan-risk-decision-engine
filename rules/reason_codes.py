"""
Reason Code Definitions

Defines all reason codes used by the Policy Rules Layer.
All policy reason codes use the POLICY_ prefix for governance and auditability.
Data error codes use the DATA_ prefix.

Author: Decision Systems Engineering
"""

from enum import Enum
from typing import List


class PolicyReasonCode(str, Enum):
    """
    Policy rule reason codes.

    These codes are returned when a policy rule is triggered.
    All policy rejections and refers must include a reason code from this enum.
    """

    # Credit Score Rules
    MIN_CREDIT_SCORE = "POLICY_MIN_CREDIT_SCORE"

    # Debt-to-Income Rules
    MAX_DEBT_TO_INCOME = "POLICY_MAX_DTI"

    # Delinquency Rules
    SEVERE_DELINQUENCY_2Y = "POLICY_SEVERE_DELINQUENCY_2Y"
    SEVERE_DELINQUENCY_5Y = "POLICY_SEVERE_DELINQUENCY_5Y"

    # Public Records Rules
    PUBLIC_RECORDS = "POLICY_PUBLIC_RECORDS"

    # Employment Rules
    NEW_EMPLOYMENT_HIGH_EXPOSURE = "POLICY_NEW_EMPLOYMENT_HIGH_EXPOSURE"
    UNSTABLE_EMPLOYMENT = "POLICY_UNSTABLE_EMPLOYMENT"

    # Credit History Rules
    THIN_FILE_HIGH_EXPOSURE = "POLICY_THIN_FILE_HIGH_EXPOSURE"

    # Income Rules
    INSUFFICIENT_INCOME = "POLICY_INSUFFICIENT_INCOME"


class DataErrorCode(str, Enum):
    """
    Data validation error codes.

    These codes are returned when data validation fails.
    Data validation failures are NOT policy decisions—they indicate
    malformed or invalid input data.
    """

    MISSING_REQUIRED_FIELD = "DATA_MISSING_REQUIRED_FIELD"
    INVALID_TYPE = "DATA_INVALID_TYPE"
    OUT_OF_BOUNDS = "DATA_OUT_OF_BOUNDS"
    INVALID_CATEGORY = "DATA_INVALID_CATEGORY"


# Group reason codes by action type for easy reference
REJECT_REASON_CODES: List[PolicyReasonCode] = [
    PolicyReasonCode.MIN_CREDIT_SCORE,
    PolicyReasonCode.MAX_DEBT_TO_INCOME,
    PolicyReasonCode.SEVERE_DELINQUENCY_2Y,
    PolicyReasonCode.SEVERE_DELINQUENCY_5Y,
    PolicyReasonCode.PUBLIC_RECORDS,
    PolicyReasonCode.UNSTABLE_EMPLOYMENT,
    PolicyReasonCode.INSUFFICIENT_INCOME,
]

REFER_REASON_CODES: List[PolicyReasonCode] = [
    PolicyReasonCode.NEW_EMPLOYMENT_HIGH_EXPOSURE,
    PolicyReasonCode.THIN_FILE_HIGH_EXPOSURE,
]

ALL_POLICY_REASON_CODES: List[PolicyReasonCode] = REJECT_REASON_CODES + REFER_REASON_CODES
