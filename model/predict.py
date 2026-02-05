"""
Model Prediction Interface

Provides online inference for the risk scoring model.
Loads trained model artifacts and computes Probability of Default (PD).

This is the ONLINE component - it loads trained artifacts and makes predictions.
The Decision Engine consumes only the PD output; model internals are encapsulated.

Author: Decision Systems Engineering
"""

import json
import pickle
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

import numpy as np
import pandas as pd

from .features import get_feature_vector
from .metadata import (
    MODEL_VERSION,
    FEATURE_NAMES,
    ARTIFACT_FILES,
)


# ============================================================================
# MODEL CLASS
# ============================================================================

class RiskScoringModel:
    """
    Logistic regression model for risk scoring.

    This class encapsulates the trained model, scaler, and metadata.
    It provides a simple interface for computing PD.
    """

    def __init__(self, model, scaler, metadata: Dict[str, Any]):
        """
        Initialize the risk scoring model.

        Args:
            model: Trained LogisticRegression model
            scaler: Fitted StandardScaler
            metadata: Model metadata dictionary
        """
        self.model = model
        self.scaler = scaler
        self.metadata = metadata

    @property
    def version(self) -> str:
        """Return model version."""
        return self.metadata.get('model_version', MODEL_VERSION)

    @property
    def feature_names(self) -> list:
        """Return ordered list of feature names."""
        return self.metadata['features']['names']

    def get_coefficients(self) -> Dict[str, float]:
        """Return model coefficients for explainability."""
        return self.metadata['coefficients']

    def get_intercept(self) -> float:
        """Return model intercept."""
        return self.metadata['intercept']


# ============================================================================
# MODEL LOADING
# ============================================================================

def load_model() -> RiskScoringModel:
    """
    Load trained model artifacts from disk.

    Returns:
        RiskScoringModel instance with loaded model, scaler, and metadata

    Raises:
        FileNotFoundError: If model artifacts don't exist
        RuntimeError: If artifacts are corrupted or incompatible
    """
    # Check that artifacts exist
    for artifact_name, artifact_path in ARTIFACT_FILES.items():
        if not Path(artifact_path).exists():
            raise FileNotFoundError(
                f"Model artifact not found: {artifact_path}\n"
                f"Please run train.py to generate model artifacts."
            )

    # Load model
    with open(ARTIFACT_FILES['model'], 'rb') as f:
        model = pickle.load(f)

    # Load scaler
    with open(ARTIFACT_FILES['scaler'], 'rb') as f:
        scaler = pickle.load(f)

    # Load metadata
    with open(ARTIFACT_FILES['metadata'], 'r') as f:
        metadata = json.load(f)

    return RiskScoringModel(model, scaler, metadata)


# ============================================================================
# PREDICTION
# ============================================================================

def predict_pd(application: Dict[str, Any], model: RiskScoringModel) -> float:
    """
    Compute Probability of Default (PD) for a loan application.

    The PD represents the likelihood that the applicant will default
    on the loan, based on the trained logistic regression model.

    Args:
        application: Dictionary containing loan application data
        model: Loaded RiskScoringModel instance

    Returns:
        PD as a float between 0.0 and 1.0

    Example:
        >>> model = load_model()
        >>> pd = predict_pd(application, model)
        >>> print(f"Probability of Default: {pd:.2%}")
        Probability of Default: 8.7%
    """
    # Extract features in the correct order
    features = get_feature_vector(application)

    # Reshape for sklearn (1, n_features)
    features_2d = features.reshape(1, -1)

    # Apply feature scaling (using the same scaler from training)
    features_scaled = model.scaler.transform(features_2d)

    # Predict probability of class 1 (default)
    # predict_proba returns [prob_class_0, prob_class_1]
    pd_prob = model.model.predict_proba(features_scaled)[0, 1]

    # Apply realistic bounds to prevent over-confidence
    # This ensures no PD is below 1% or above 35% (matching training distribution)
    pd_prob = max(float(pd_prob), 0.01)    # 1% floor
    pd_prob = min(float(pd_prob), 0.35)    # 35% ceiling

    return pd_prob


def predict_pd_batch(
    applications: list,
    model: RiskScoringModel
) -> np.ndarray:
    """
    Compute PD for multiple applications (batch prediction).

    Args:
        applications: List of application dictionaries
        model: Loaded RiskScoringModel instance

    Returns:
        1D numpy array of PD values
    """
    from .features import extract_features

    # Extract features for all applications
    feature_dicts = [extract_features(app) for app in applications]
    X = pd.DataFrame(feature_dicts)[FEATURE_NAMES]

    # Scale features
    X_scaled = model.scaler.transform(X)

    # Predict PD
    pd_probs = model.model.predict_proba(X_scaled)[:, 1]

    return pd_probs


# ============================================================================
# EXPLAINABILITY
# ============================================================================

def explain_prediction(application: Dict[str, Any], model: RiskScoringModel) -> Dict[str, Any]:
    """
    Provide a simple explanation of the prediction.

    Returns feature contributions to the log-odds.

    Args:
        application: Dictionary containing loan application data
        model: Loaded RiskScoringModel instance

    Returns:
        Dictionary with PD and feature contributions
    """
    # Extract features
    features = get_feature_vector(application)
    features_2d = features.reshape(1, -1)
    features_scaled = model.scaler.transform(features_2d)

    # Get contribution of each feature to the log-odds
    # log_odds = intercept + sum(coef_i * feature_i)
    intercept = model.get_intercept()
    coefficients = model.get_coefficients()

    contributions = {}
    for i, feature_name in enumerate(FEATURE_NAMES):
        coef = coefficients[feature_name]
        scaled_feature = features_scaled[0, i]
        contribution = coef * scaled_feature
        contributions[feature_name] = float(contribution)

    # Calculate total log-odds
    total_log_odds = intercept + sum(contributions.values())

    # Calculate PD
    pd = predict_pd(application, model)

    return {
        'pd': pd,
        'log_odds': total_log_odds,
        'intercept': intercept,
        'feature_contributions': contributions,
    }
