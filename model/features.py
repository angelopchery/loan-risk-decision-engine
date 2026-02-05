"""
Feature Extraction and Engineering

Handles feature extraction, engineering, and preparation for the risk scoring model.

All features are extracted from loan application data in a consistent,
deterministic manner. The order of features is fixed and must match
the model's training feature order.

Author: Decision Systems Engineering
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List
import math


def extract_features(application: Dict[str, Any]) -> Dict[str, float]:
    """
    Extract and engineer features from a loan application.

    Features:
    1. credit_score - Raw credit score (300-850)
    2. debt_to_income_ratio - Raw DTI (0-1)
    3. delinquencies_2y - Recent delinquency count
    4. credit_history_length - Credit history in years
    5. employment_years - Employment stability
    6. log_annual_income - Log-transformed income (better scaling)
    7. loan_to_income_ratio - Exposure relative to income

    Note: annual_income is log-transformed because:
    - Income has a long right-tailed distribution
    - Log transformation linearizes the relationship
    - Reduces influence of extreme outliers
    - Standard practice in credit risk modeling

    Args:
        application: Dictionary containing loan application data

    Returns:
        Dictionary of feature names to feature values
    """
    features = {}

    # Direct features (no transformation)
    features['credit_score'] = float(application['credit_score'])
    features['debt_to_income_ratio'] = float(application['debt_to_income_ratio'])
    features['delinquencies_2y'] = float(application['delinquencies_2y'])
    features['credit_history_length'] = float(application['credit_history_length'])
    features['employment_years'] = float(application['employment_years'])

    # Log-transform income (handles long-tailed distribution)
    # log(income) compresses the range and reduces outlier influence
    annual_income = float(application['annual_income'])
    features['log_annual_income'] = math.log(annual_income)

    # Derived feature: loan-to-income ratio
    # Captures exposure burden relative to repayment capacity
    loan_amount = float(application['loan_amount'])
    features['loan_to_income_ratio'] = loan_amount / annual_income

    return features


def get_feature_matrix(applications: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    Extract features from multiple applications into a feature matrix.

    Args:
        applications: List of application dictionaries

    Returns:
        DataFrame with features as columns and applications as rows
    """
    feature_list = [extract_features(app) for app in applications]
    return pd.DataFrame(feature_list)


def get_feature_vector(application: Dict[str, Any]) -> np.ndarray:
    """
    Extract features from a single application as a vector.

    Returns features in the order required by the model.

    Args:
        application: Dictionary containing loan application data

    Returns:
        1D numpy array of feature values in fixed order
    """
    from .metadata import FEATURE_NAMES

    features = extract_features(application)

    # Return in fixed order (required for model prediction)
    return np.array([features[name] for name in FEATURE_NAMES])
