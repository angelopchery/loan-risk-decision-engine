"""
Decision Engine Module

Implements the core decision logic for credit risk assessment.

This module coordinates:
- Risk band assignment (PD -> risk category)
- Exposure band assignment (loan amount -> exposure category)
- Decision confidence estimation
- Final decision routing
- Override and escalation logic

Author: Decision Systems Engineering
"""

from engine.risk_bands import (
    RiskBand,
    RiskBandConfig,
    RiskBandAssignment,
    assign_risk_band,
    assign_risk_band_with_explanation,
)

from engine.exposure_bands import (
    ExposureBand,
    ExposureBandConfig,
    ExposureBandAssignment,
    assign_exposure_band,
    assign_exposure_band_with_explanation,
)

from engine.confidence import (
    ConfidenceBand,
    ConfidenceConfig,
    ConfidenceEstimator,
    calculate_confidence,
    assign_confidence_band,
    estimate_confidence_with_explanation,
)

from engine.decision import (
    DecisionType,
    DecisionConfig,
    DecisionRouter,
    DecisionResult,
    route_decision,
)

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

from engine.decision_engine import (
    DecisionEngine,
    DecisionEngineResult,
    get_default_engine,
    process_application,
    batch_process_applications,
)

__all__ = [
    'RiskBand',
    'RiskBandConfig',
    'RiskBandAssignment',
    'assign_risk_band',
    'assign_risk_band_with_explanation',
    'ExposureBand',
    'ExposureBandConfig',
    'ExposureBandAssignment',
    'assign_exposure_band',
    'assign_exposure_band_with_explanation',
    'ConfidenceBand',
    'ConfidenceConfig',
    'ConfidenceEstimator',
    'calculate_confidence',
    'assign_confidence_band',
    'estimate_confidence_with_explanation',
    'DecisionType',
    'DecisionConfig',
    'DecisionRouter',
    'DecisionResult',
    'route_decision',
    'OverrideType',
    'OverrideLevel',
    'OverrideConfig',
    'OverrideRecord',
    'EscalationRecord',
    'OverrideManager',
    'get_required_authorization_level',
    'validate_override_authorization',
    'DecisionEngine',
    'DecisionEngineResult',
    'get_default_engine',
    'process_application',
    'batch_process_applications',
]
