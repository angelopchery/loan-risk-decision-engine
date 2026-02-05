"""
FastAPI REST API for Credit Risk Decision Engine

Provides HTTP endpoints for:
- Single application processing
- Batch application processing
- Health checks and system status

Author: Decision Systems Engineering
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import decision engine
from engine.decision_engine import (
    DecisionEngine,
    DecisionEngineResult,
    get_default_engine,
)
from engine.decision import DecisionType
from engine.override import OverrideLevel

# ============================================================================
# FASTAPI APP
# ============================================================================

app = FastAPI(
    title="Credit Risk Decision Engine API",
    description="Automated credit risk assessment and loan decision routing",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global engine instance
engine = get_default_engine()

# Mount static files for React frontend
frontend_build_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "build")
if os.path.exists(frontend_build_path):
    app.mount("/static", StaticFiles(directory=os.path.join(frontend_build_path, "static")), name="static")
    logger.info(f"Serving static files from {frontend_build_path}")


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class LoanApplication(BaseModel):
    """Loan application request model."""
    application_id: str = Field(..., description="Unique application identifier")
    credit_score: int = Field(..., ge=300, le=850, description="Credit score (300-850)")
    annual_income: float = Field(..., gt=0, description="Annual income in USD")
    loan_amount: float = Field(..., gt=0, description="Requested loan amount in USD")
    debt_to_income_ratio: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Debt-to-income ratio (0-1)"
    )
    delinquencies_2y: int = Field(
        ...,
        ge=0,
        description="Number of delinquencies in last 2 years"
    )
    delinquencies_5y: int = Field(
        ...,
        ge=0,
        description="Number of delinquencies in last 5 years"
    )
    public_records: int = Field(
        ...,
        ge=0,
        description="Number of public records (bankruptcies, liens, etc.)"
    )
    credit_history_length: float = Field(
        ...,
        ge=0.1,
        description="Length of credit history in years"
    )
    employment_years: float = Field(
        ...,
        ge=0.0,
        description="Years at current employment"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "application_id": "APP001",
                "credit_score": 780,
                "annual_income": 95000,
                "loan_amount": 25000,
                "debt_to_income_ratio": 0.15,
                "delinquencies_2y": 0,
                "delinquencies_5y": 0,
                "public_records": 0,
                "credit_history_length": 15,
                "employment_years": 8,
            }
        }
    }


class DecisionResponse(BaseModel):
    """Decision response model."""
    application_id: str
    timestamp: str
    final_decision: str
    confidence_score: float
    risk_band: Optional[str]
    exposure_band: Optional[str]
    confidence_band: Optional[str]
    reason_codes: List[str]
    policy_passed: bool
    policy_decision: Optional[str]

    model_config = {
        "json_schema_extra": {
            "example": {
                "application_id": "APP001",
                "timestamp": "2026-02-04T23:12:42.146853",
                "final_decision": "APPROVE",
                "confidence_score": 0.9186,
                "risk_band": "LOW",
                "exposure_band": "MEDIUM",
                "confidence_band": "VERY_HIGH",
                "reason_codes": ["LOW_RISK_LOW", "ACCEPTABLE_EXPOSURE_MEDIUM", "AUTO_APPROVED"],
                "policy_passed": True,
                "policy_decision": None,
            }
        }
    }


class DetailedDecisionResponse(DecisionResponse):
    """Detailed decision response with all intermediate outputs."""
    pd: Optional[float]
    risk_band_explanation: Optional[Dict[str, Any]]
    exposure_band_explanation: Optional[Dict[str, Any]]
    confidence_explanation: Optional[Dict[str, Any]]
    override_record: Optional[Dict[str, Any]]
    escalation_record: Optional[Dict[str, Any]]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    model_version: str
    engine_ready: bool


class BatchProcessResponse(BaseModel):
    """Batch processing response."""
    total_applications: int
    successful: int
    failed: int
    processing_time_seconds: float
    results: List[DecisionResponse]


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/api", tags=["Root"])
async def api_info():
    """Root endpoint with API information."""
    return {
        "name": "Credit Risk Decision Engine API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "process": "/process",
            "batch": "/batch",
            "docs": "/docs",
        }
    }


# Serve React frontend for all other routes
@app.get("/{full_path:path}", include_in_schema=False)
async def serve_react_app(full_path: str):
    """Serve the React frontend for all non-API routes."""
    index_file = os.path.join(frontend_build_path, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"error": "Frontend not built. Run 'npm run build' in the frontend directory."}


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """
    Health check endpoint.

    Returns system status, model version, and engine readiness.
    """
    try:
        model_version = engine.model.version
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now().isoformat(),
            model_version=model_version,
            engine_ready=True,
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            timestamp=datetime.now().isoformat(),
            model_version="unknown",
            engine_ready=False,
        )


@app.post(
    "/process",
    response_model=DetailedDecisionResponse,
    tags=["Decision"],
    summary="Process a loan application",
    description="Submit a single loan application for automated credit risk assessment"
)
async def process_application(application: LoanApplication):
    """
    Process a single loan application through the complete decision pipeline.

    Returns:
        DetailedDecisionResponse: Complete decision with all intermediate outputs
    """
    try:
        logger.info(f"Processing application: {application.application_id}")

        # Convert to dict
        app_dict = application.dict()

        # Process through decision engine
        result: DecisionEngineResult = engine.process_application(app_dict)

        # Build response
        response = DetailedDecisionResponse(
            application_id=result.application_id,
            timestamp=result.timestamp.isoformat(),
            final_decision=result.final_decision.value,
            confidence_score=result.confidence or 0.0,
            risk_band=result.risk_band.value if result.risk_band else None,
            exposure_band=result.exposure_band.value if result.exposure_band else None,
            confidence_band=result.confidence_band.value if result.confidence_band else None,
            reason_codes=result.decision_result.reason_codes if result.decision_result else [],
            policy_passed=result.policy_passed,
            policy_decision=result.policy_result.decision if result.policy_result else None,
            pd=result.pd,
            risk_band_explanation=result.risk_band_explanation,
            exposure_band_explanation=result.exposure_band_explanation,
            confidence_explanation=result.confidence_explanation,
            override_record=result.override_record.to_dict() if result.override_record else None,
            escalation_record=result.escalation_record.to_dict() if result.escalation_record else None,
        )

        logger.info(f"Application {application.application_id} -> {response.final_decision}")
        return response

    except Exception as e:
        logger.error(f"Error processing application {application.application_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing application: {str(e)}"
        )


@app.post(
    "/batch",
    response_model=BatchProcessResponse,
    tags=["Decision"],
    summary="Process multiple applications",
    description="Submit multiple loan applications for batch processing"
)
async def process_batch(applications: List[LoanApplication]):
    """
    Process multiple loan applications in batch.

    Returns:
        BatchProcessResponse: Summary and results for all applications
    """
    start_time = datetime.now()
    successful = []
    failed = []

    try:
        logger.info(f"Batch processing {len(applications)} applications")

        # Convert to list of dicts
        apps_dict = [app.dict() for app in applications]

        # Process batch
        results = engine.batch_process_applications(apps_dict)

        # Build responses
        for result in results:
            try:
                response = DecisionResponse(
                    application_id=result.application_id,
                    timestamp=result.timestamp.isoformat(),
                    final_decision=result.final_decision.value,
                    confidence_score=result.confidence or 0.0,
                    risk_band=result.risk_band.value if result.risk_band else None,
                    exposure_band=result.exposure_band.value if result.exposure_band else None,
                    confidence_band=result.confidence_band.value if result.confidence_band else None,
                    reason_codes=result.decision_result.reason_codes if result.decision_result else [],
                    policy_passed=result.policy_passed,
                    policy_decision=result.policy_result.decision if result.policy_result else None,
                )
                successful.append(response)
            except Exception as e:
                logger.error(f"Error formatting result for {result.application_id}: {e}")
                failed.append(result.application_id)

        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()

        logger.info(f"Batch complete: {len(successful)} successful, {len(failed)} failed")

        return BatchProcessResponse(
            total_applications=len(applications),
            successful=len(successful),
            failed=len(failed),
            processing_time_seconds=processing_time,
            results=successful,
        )

    except Exception as e:
        logger.error(f"Error in batch processing: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error in batch processing: {str(e)}"
        )


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(ValueError)
async def value_error_handler(request, exc: ValueError):
    """Handle value errors."""
    logger.error(f"Value error: {exc}")
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
