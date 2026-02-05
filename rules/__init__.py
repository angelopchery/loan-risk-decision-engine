"""
Policy Rules Layer

This module contains the policy rules and data validation logic for the
Credit Risk Decision Engine.

Modules:
    reason_codes: Reason code constants and enums
    validation: Data validation rules (non-policy)
    policy: Policy rules (hard constraints)

Usage:
    from rules import evaluate_policy, validate_application_data

    # Validate data first
    validation_result = validate_application_data(application_dict)

    # Then evaluate policy rules
    policy_result = evaluate_policy(application_dict)
"""

from .policy import PolicyResult, evaluate_policy
from .validation import ValidationResult, ValidationError, validate_application_data
from .reason_codes import PolicyReasonCode, DataErrorCode

__all__ = [
    'PolicyResult',
    'evaluate_policy',
    'ValidationResult',
    'ValidationError',
    'validate_application_data',
    'PolicyReasonCode',
    'DataErrorCode',
]
