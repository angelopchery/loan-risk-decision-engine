"""
API Models (Pydantic Schemas)

Request and response models for the REST API.

Author: Decision Systems Engineering
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime


# ============================================================================
# REQUEST MODELS
# ============================================================================

class LoanApplicationRequest(BaseModel):
    """Loan application request schema."""

    # Application metadata
    application_id: str = Field(..., description="Unique application identifier")
    application_date: str = Field(..., description="Application date (ISO format)")

    # Applicant information
    age: int = Field(..., ge=18, le=100, description="Applicant age")
    employment_years: float = Field(..., ge=0, description="Years at current employment")
    home_ownership: str = Field(..., description="Home ownership status")
    annual_income: float = Field(..., gt=0, description="Annual income")

    # Credit information
    credit_score: int = Field(..., ge=300, le=850, description="Credit score")
    credit_history_length: float = Field(..., ge=0, description="Length of credit history (years)")
    delinquencies_2y: int = Field(..., ge=0, description="Delinquencies in last 2 years")
    delinquencies_5y: int = Field(..., ge=0, description="Delinquencies in last 5 years")
    public_records: int = Field(..., ge=0, description="Number of public records")

    # Loan information
    loan_amount: float = Field(..., gt=0, description="Requested loan amount")
    loan_purpose: str = Field(..., description="Purpose of the loan")
    loan_term: int = Field(..., gt=0, description="Loan term in months")

    debt_to_income_ratio: float = Field(..., ge=0, le=1, description="Debt-to-income ratio")

    @validator('application_date')
    def validate_application_date(cls, v):
        """Validate application date format."""
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
        except ValueError:
            raise ValueError('application_date must be a valid ISO 8601 datetime')
        return v

    @validator('home_ownership')
    def validate_home_ownership(cls, v):
        """Validate home ownership status."""
        valid_values = ['RENT', 'MORTGAGE', 'OWN', 'OTHER']
        if v.upper() not in valid_values:
            raise ValueError(f'home_ownership must be one of {valid_values}')
        return v.upper()

    @validator('loan_purpose')
    def validate_loan_purpose(cls, v):
        """Validate loan purpose."""
        valid_purposes = [
            'debt_consolidation',
            'credit_card',
            'home_improvement',
            'major_purchase',
            'medical',
            'moving',
            'vacation',
            'other',
        ]
        if v.lower().replace('-', '_') not in valid_purposes:
            raise ValueError(f'loan_purpose must be one of {valid_purposes}')
        return v.lower().replace('-', '_')

    class Config:
        json_schema_extra = {
            "example": {
                "application_id": "APP-2024-001",
                "application_date": "2024-02-01T00:00:00",
                "age": 38,
                "employment_years": 5.0,
                "home_ownership": "MORTGAGE",
                "annual_income": 75000,
                "credit_score": 700,
                "credit_history_length": 8.0,
                "delinquencies_2y": 0,
                "delinquencies_5y": 0,
                "public_records": 0,
                "loan_amount": 15000,
                "loan_purpose": "debt_consolidation",
                "loan_term": 36,
                "debt_to_income_ratio": 0.30,
            }
        }


class OverrideRequest(BaseModel):
    """Manual override request schema."""

    target_decision: str = Field(..., description="Target decision (APPROVE, REFER, REJECT)")
    override_reason: str = Field(..., min_length=10, description="Reason for override")
    overrider_id: str = Field(..., description="ID of the person performing override")
    overrider_name: str = Field(..., description="Name of the person performing override")
    overrider_level: str = Field(..., description="Authorization level")
    additional_notes: Optional[str] = Field(None, description="Additional notes")
    approval_reference: Optional[str] = Field(None, description="Reference to approval document")

    @validator('target_decision')
    def validate_target_decision(cls, v):
        """Validate target decision."""
        valid_decisions = ['APPROVE', 'REFER', 'REJECT', 'ESCALATE']
        if v.upper() not in valid_decisions:
            raise ValueError(f'target_decision must be one of {valid_decisions}')
        return v.upper()

    @validator('overrider_level')
    def validate_overrider_level(cls, v):
        """Validate overrider level."""
        valid_levels = [
            'UNDERWRITER',
            'SENIOR_UNDERWRITER',
            'CREDIT_COMMITTEE',
            'CHIEF_CREDIT_OFFICER',
        ]
        if v.upper() not in valid_levels:
            raise ValueError(f'overrider_level must be one of {valid_levels}')
        return v.upper()

    class Config:
        json_schema_extra = {
            "example": {
                "target_decision": "APPROVE",
                "override_reason": "Strong compensating factors - long customer relationship",
                "overrider_id": "UW-001",
                "overrider_name": "John Smith",
                "overrider_level": "UNDERWRITER",
                "additional_notes": "Customer has been with bank for 10 years",
            }
        }


# ============================================================================
# RESPONSE MODELS
# ============================================================================

class PolicyEvaluationResponse(BaseModel):
    """Policy evaluation result."""

    passed: bool
    decision: str
    blocking_reason: Optional[str] = None
    reason_codes: List[str] = []


class ModelAssessmentResponse(BaseModel):
    """Model assessment result."""

    pd: float = Field(..., description="Probability of Default")
    pd_percentage: float = Field(..., description="Probability of Default as percentage")
    risk_band: str = Field(..., description="Risk band classification")
    confidence: float = Field(..., description="Confidence score")
    confidence_band: str = Field(..., description="Confidence band classification")


class ExposureAssessmentResponse(BaseModel):
    """Exposure assessment result."""

    exposure_band: str = Field(..., description="Exposure band classification")
    loan_amount: float = Field(..., description="Loan amount")
    annual_income: float = Field(..., description="Annual income")
    lti_ratio: float = Field(..., description="Loan-to-income ratio")


class DecisionResponse(BaseModel):
    """Final decision result."""

    decision: str = Field(..., description="Final decision")
    reason_codes: List[str] = Field(..., description="Reason codes for decision")


class OverrideResponse(BaseModel):
    """Override result."""

    original_decision: str
    override_type: str
    override_level: str
    override_reason: str
    overrider_name: str
    timestamp: str


class DecisionEngineResponse(BaseModel):
    """Complete decision engine response."""

    # Application metadata
    application_id: str
    timestamp: str

    # Policy evaluation
    policy: PolicyEvaluationResponse

    # Model assessment
    model: ModelAssessmentResponse

    # Exposure assessment
    exposure: ExposureAssessmentResponse

    # Final decision
    decision: DecisionResponse

    # Override (if applicable)
    override: Optional[OverrideResponse] = None


class BatchProcessRequest(BaseModel):
    """Batch processing request."""

    applications: List[LoanApplicationRequest] = Field(
        ...,
        min_items=1,
        max_items=100,
        description="List of applications to process (max 100)"
    )


class BatchProcessResponse(BaseModel):
    """Batch processing response."""

    results: List[DecisionEngineResponse]
    total_count: int
    approval_count: int
    rejection_count: int
    refer_count: int
    escalate_count: int


# ============================================================================
# ERROR MODELS
# ============================================================================

class ErrorResponse(BaseModel):
    """Error response schema."""

    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: str = Field(..., description="Error timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Invalid application data",
                "details": {"field": "credit_score", "issue": "must be between 300 and 850"},
                "timestamp": "2024-02-01T12:00:00Z",
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    model_loaded: bool = Field(..., description="Whether the model is loaded")
    timestamp: str = Field(..., description="Health check timestamp")
