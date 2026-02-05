"""
Model Metadata and Configuration

Defines version information, feature definitions, and model hyperparameters.

Author: Decision Systems Engineering
"""

from typing import List


# ============================================================================
# MODEL VERSION
# ============================================================================

MODEL_VERSION = "v1.0"
MODEL_NAME = "credit_risk_logistic_regression"


# ============================================================================
# FEATURE DEFINITIONS
# ============================================================================

# Ordered list of features used by the model
FEATURE_NAMES: List[str] = [
    'credit_score',
    'debt_to_income_ratio',
    'delinquencies_2y',
    'credit_history_length',
    'employment_years',
    'log_annual_income',  # Log-transformed for better scaling
    'loan_to_income_ratio',
]

# Feature display names for explainability
FEATURE_DISPLAY_NAMES = {
    'credit_score': 'Credit Score',
    'debt_to_income_ratio': 'Debt-to-Income Ratio',
    'delinquencies_2y': 'Delinquencies (2 Years)',
    'credit_history_length': 'Credit History Length (Years)',
    'employment_years': 'Employment Years',
    'log_annual_income': 'Log(Annual Income)',
    'loan_to_income_ratio': 'Loan-to-Income Ratio',
}


# ============================================================================
# MODEL CONFIGURATION
# ============================================================================

class ModelConfig:
    """Model hyperparameters and configuration."""

    # Logistic Regression hyperparameters
    LOGISTIC_REGRESSION_PARAMS = {
        'penalty': 'l2',
        'C': 0.5,  # Moderate regularization
        'max_iter': 1000,
        'solver': 'lbfgs',
        'random_state': 42,
        'verbose': 0,
    }

    # Training/Test split
    TRAIN_TEST_SPLIT = 0.8
    STRATIFY_BY_LABEL = True

    # Feature scaling
    USE_STANDARD_SCALER = True

    # Random seed for reproducibility
    RANDOM_STATE = 42


# ============================================================================
# LABEL GENERATION CONFIGURATION
# ============================================================================

class LabelGenerationConfig:
    """
    Configuration for generating synthetic default labels.

    Uses credit-score-band-based base rates with multiplicative adjustments.
    Balanced to create realistic PD distributions with moderate overlap.
    """

    # Base default rates by credit score band (balanced for realistic AUC)
    # Goal: AUC 0.70-0.85, not too high (over-confident), not too low (no signal)
    BASE_DEFAULT_RATES = {
        (300, 579): 0.20,   # Subprime: 20% default rate
        (580, 659): 0.14,   # Near-prime: 14% default rate
        (660, 699): 0.09,   # Prime: 9% default rate
        (700, 749): 0.05,   # Very Good: 5% default rate
        (750, 850): 0.03,   # Excellent: 3% default rate
    }

    # Adjustment factors (moderate - allow some signal from features)
    DTI_ADJUSTMENT_FACTOR = 0.4  # Moderate DTI effect
    DELINQUENCY_ADJUSTMENT_FACTOR = 0.3  # Moderate delinquency effect

    # Noise for overlap (moderate)
    NOISE_MEAN = 0.0
    NOISE_STD = 0.05  # 5% standard deviation (moderate overlap)

    # Default rate bounds
    MIN_DEFAULT_RATE = 0.01  # 1% floor
    MAX_DEFAULT_RATE = 0.35  # 35% cap


# ============================================================================
# MODEL ARTIFACTS
# ============================================================================

ARTIFACTS_DIR = 'model/artifacts'

ARTIFACT_FILES = {
    'model': f'{ARTIFACTS_DIR}/model.pkl',
    'scaler': f'{ARTIFACTS_DIR}/scaler.pkl',
    'metadata': f'{ARTIFACTS_DIR}/model_metadata.json',
}
