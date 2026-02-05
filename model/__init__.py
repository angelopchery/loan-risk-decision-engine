"""
Risk Scoring Model Module

This module contains the logistic regression model for estimating
Probability of Default (PD) for loan applications.

The model is trained offline on historical data and loaded for online inference.
Only the PD output is exposed to the Decision Engine; model internals are encapsulated.

Modules:
    features: Feature extraction and engineering
    metadata: Model version and configuration constants
    train: Training script (offline, generates labeled data)
    predict: Inference interface (online, loads trained model)

Usage:
    from model import load_model, predict_pd

    # Load trained model
    model = load_model()

    # Predict PD for an application
    pd = predict_pd(application, model)
"""

from .predict import load_model, predict_pd, RiskScoringModel
from .metadata import MODEL_VERSION, ModelConfig

__all__ = [
    'load_model',
    'predict_pd',
    'RiskScoringModel',
    'MODEL_VERSION',
    'ModelConfig',
]
