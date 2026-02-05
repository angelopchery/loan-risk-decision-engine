"""
Data Validation Module

Handles data validation for loan applications.

This is NOT policy evaluation—it validates data integrity before
policy rules are applied. Validation failures should return errors
to the API layer, not policy decisions.

Author: Decision Systems Engineering
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, validator
from datetime import datetime

from .reason_codes import DataErrorCode


class ValidationResult(BaseModel):
    """Result of data validation."""
    is_valid: bool
    errors: List[str] = Field(default_factory=list)
    error_codes: List[DataErrorCode] = Field(default_factory=list)


class ValidationError(Exception):
    """Raised when data validation fails."""

    def __init__(self, message: str, error_code: DataErrorCode):
        self.message = message
        self.error_code = error_code
        super().__init__(f"{error_code.value}: {message}")


class LoanApplicationValidation(BaseModel):
    """
    Pydantic model for loan application data validation.

    This defines the expected schema and validation rules for loan applications.
    """

    # Identifiers
    application_id: str = Field(..., min_length=1)
    application_date: datetime

    # Demographics
    age: int = Field(..., ge=21, le=75)
    employment_years: float = Field(..., ge=0)
    home_ownership: str = Field(...)

    # Financial Capacity
    annual_income: float = Field(..., ge=15000)
    debt_to_income_ratio: float = Field(..., ge=0, le=1)

    # Credit History
    credit_score: int = Field(..., ge=300, le=850)
    credit_history_length: float = Field(..., ge=0)
    delinquencies_2y: int = Field(..., ge=0)
    delinquencies_5y: int = Field(..., ge=0)
    public_records: int = Field(..., ge=0)

    # Loan Request
    loan_amount: float = Field(..., ge=1000, le=100000)
    loan_purpose: str = Field(...)
    loan_term: int = Field(...)

    @validator('home_ownership')
    def validate_home_ownership(cls, v):
        valid_values = {'RENT', 'OWN', 'MORTGAGE', 'OTHER'}
        if v not in valid_values:
            raise ValueError(f"Must be one of {valid_values}")
        return v

    @validator('loan_purpose')
    def validate_loan_purpose(cls, v):
        valid_values = {
            'debt_consolidation',
            'home_improvement',
            'medical',
            'education',
            'small_business',
            'vehicle',
            'personal',
            'other',
        }
        if v not in valid_values:
            raise ValueError(f"Must be one of {valid_values}")
        return v

    @validator('loan_term')
    def validate_loan_term(cls, v):
        valid_values = {12, 36, 60}
        if v not in valid_values:
            raise ValueError(f"Must be one of {valid_values}")
        return v

    @validator('delinquencies_5y')
    def validate_delinquency_consistency(cls, v, values):
        """Ensure 5-year delinquencies are not less than 2-year delinquencies."""
        if 'delinquencies_2y' in values and v < values['delinquencies_2y']:
            raise ValueError("Must be >= delinquencies_2y")
        return v


def validate_application_data(application: Dict[str, Any]) -> ValidationResult:
    """
    Validate loan application data.

    Performs schema validation and logical consistency checks.
    This is NOT policy evaluation—it's data integrity validation.

    Args:
        application: Dictionary containing loan application data

    Returns:
        ValidationResult with is_valid=True if all checks pass
        ValidationResult with is_valid=False and error details if validation fails

    Raises:
        ValidationError: If critical validation fails (e.g., missing required fields)
    """
    errors = []
    error_codes = []

    # Check for missing required fields
    required_fields = [
        'application_id',
        'application_date',
        'age',
        'employment_years',
        'home_ownership',
        'annual_income',
        'debt_to_income_ratio',
        'credit_score',
        'credit_history_length',
        'delinquencies_2y',
        'delinquencies_5y',
        'public_records',
        'loan_amount',
        'loan_purpose',
        'loan_term',
    ]

    for field in required_fields:
        if field not in application:
            errors.append(f"Missing required field: {field}")
            error_codes.append(DataErrorCode.MISSING_REQUIRED_FIELD)

    if errors:
        return ValidationResult(is_valid=False, errors=errors, error_codes=error_codes)

    # Use Pydantic for detailed validation
    try:
        LoanApplicationValidation(**application)
        return ValidationResult(is_valid=True)

    except ValueError as e:
        error_msg = str(e)

        # Map common validation errors to error codes
        if 'missing' in error_msg.lower() or 'required' in error_msg.lower():
            error_codes.append(DataErrorCode.MISSING_REQUIRED_FIELD)
        elif 'out of range' in error_msg.lower() or 'greater than' in error_msg.lower() or 'less than' in error_msg.lower():
            error_codes.append(DataErrorCode.OUT_OF_BOUNDS)
        elif 'must be one of' in error_msg.lower():
            error_codes.append(DataErrorCode.INVALID_CATEGORY)
        else:
            error_codes.append(DataErrorCode.INVALID_TYPE)

        errors.append(error_msg)
        return ValidationResult(is_valid=False, errors=errors, error_codes=error_codes)

    except Exception as e:
        # Catch any unexpected errors
        errors.append(f"Unexpected validation error: {str(e)}")
        error_codes.append(DataErrorCode.INVALID_TYPE)
        return ValidationResult(is_valid=False, errors=errors, error_codes=error_codes)
