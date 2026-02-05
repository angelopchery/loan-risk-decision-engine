"""
Model Training Script

This script trains the logistic regression risk scoring model.

Training Process:
1. Load synthetic loan applications
2. Filter for applications that pass Policy Rules Layer
3. Generate default labels using credit-score-band-based approach
4. Split into train/test sets
5. Train logistic regression model
6. Evaluate performance
7. Save model artifacts for inference

This is an OFFLINE process - run once to generate model artifacts.

Author: Decision Systems Engineering
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    roc_auc_score,
    brier_score_loss,
    precision_score,
    recall_score,
    confusion_matrix,
    classification_report
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import pickle

# Import from sibling modules
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from model.features import get_feature_matrix, extract_features
from model.metadata import (
    MODEL_VERSION,
    MODEL_NAME,
    FEATURE_NAMES,
    FEATURE_DISPLAY_NAMES,
    ModelConfig,
    LabelGenerationConfig,
    ARTIFACTS_DIR,
    ARTIFACT_FILES,
)
from rules import evaluate_policy


# ============================================================================
# LABEL GENERATION
# ============================================================================

def get_credit_score_band(credit_score: int) -> Tuple[int, int]:
    """Return the credit score band (low, high) for a given score."""
    for (low, high) in LabelGenerationConfig.BASE_DEFAULT_RATES.keys():
        if low <= credit_score <= high:
            return (low, high)
    raise ValueError(f"Credit score {credit_score} out of range")


def generate_default_label(application: Dict[str, Any], rng) -> int:
    """
    Generate a binary default label (1 = default, 0 = paid).

    Uses credit-score-band-based base rate with multiplicative adjustments
    for DTI and recent delinquencies.

    Label Generation Formula:
        base_rate = BASE_DEFAULT_RATES[credit_band]
        adjusted_rate = base_rate * (1 + DTI * 0.5) * (1 + delinquencies_2y * 0.3)
        adjusted_rate += noise
        adjusted_rate = clip(adjusted_rate, 0, 0.50)
        label = 1 if random() < adjusted_rate else 0

    Args:
        application: Dictionary containing application data
        rng: Random number generator (passed in to avoid re-seeding)

    Returns:
        1 if default, 0 if paid
    """

    # Get base default rate from credit score band
    band = get_credit_score_band(application['credit_score'])
    base_rate = LabelGenerationConfig.BASE_DEFAULT_RATES[band]

    # Apply multiplicative adjustments
    dti_adjustment = 1 + application['debt_to_income_ratio'] * LabelGenerationConfig.DTI_ADJUSTMENT_FACTOR
    delinquency_adjustment = 1 + application['delinquencies_2y'] * LabelGenerationConfig.DELINQUENCY_ADJUSTMENT_FACTOR

    adjusted_rate = base_rate * dti_adjustment * delinquency_adjustment

    # Add noise for realism (not deterministic)
    noise = rng.normal(
        LabelGenerationConfig.NOISE_MEAN,
        LabelGenerationConfig.NOISE_STD
    )
    adjusted_rate += noise

    # Apply bounds (realistic range with floor and ceiling)
    adjusted_rate = max(adjusted_rate, LabelGenerationConfig.MIN_DEFAULT_RATE)
    adjusted_rate = min(adjusted_rate, LabelGenerationConfig.MAX_DEFAULT_RATE)

    # Generate binary label
    if rng.random() < adjusted_rate:
        return 1  # Default
    else:
        return 0  # Paid


def generate_labels(applications: List[Dict[str, Any]]) -> List[int]:
    """
    Generate default labels for multiple applications.

    Args:
        applications: List of application dictionaries

    Returns:
        List of binary labels (1 = default, 0 = paid)
    """
    rng = np.random.default_rng(ModelConfig.RANDOM_STATE)
    labels = []

    for app in applications:
        # Generate label using the function above, passing rng
        label = generate_default_label(app, rng)
        labels.append(label)

    return labels


# ============================================================================
# DATA PREPARATION
# ============================================================================

def load_applications(csv_path: str = 'data/loan_applications.csv') -> List[Dict[str, Any]]:
    """Load applications from CSV."""
    df = pd.read_csv(csv_path)
    return df.to_dict('records')


def filter_policy_passing(applications: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Filter applications to only those that pass Policy Rules Layer.

    IMPORTANT: Model is trained ONLY on policy-passing applications.
    This prevents policy leakage and ensures policy dominance over scoring.

    Args:
        applications: List of application dictionaries

    Returns:
        List of applications that passed policy rules
    """
    policy_passing = []

    for app in applications:
        policy_result = evaluate_policy(app)
        if policy_result.passed:
            policy_passing.append(app)

    print(f"Policy Filtering: {len(applications)} -> {len(policy_passing)} applications")
    print(f"Rejection Rate: {(1 - len(policy_passing)/len(applications))*100:.1f}%")

    return policy_passing


def prepare_training_data(
    applications: List[Dict[str, Any]]
) -> Tuple[pd.DataFrame, np.ndarray]:
    """
    Prepare feature matrix and labels for training.

    Args:
        applications: List of application dictionaries (must pass policy rules)

    Returns:
        X (DataFrame): Feature matrix
        y (ndarray): Binary labels
    """
    # Extract features
    X = get_feature_matrix(applications)

    # Generate labels
    y = np.array(generate_labels(applications))

    # Ensure correct feature order
    X = X[FEATURE_NAMES]

    return X, y


# ============================================================================
# MODEL TRAINING
# ============================================================================

def train_model(X_train: pd.DataFrame, y_train: np.ndarray) -> LogisticRegression:
    """
    Train logistic regression model.

    Args:
        X_train: Training feature matrix
        y_train: Training labels

    Returns:
        Trained LogisticRegression model
    """
    model = LogisticRegression(**ModelConfig.LOGISTIC_REGRESSION_PARAMS)

    print("\nTraining Model...")
    print(f"  Samples: {len(X_train)}")
    print(f"  Default Rate: {y_train.mean():.2%}")
    print(f"  Features: {len(X_train.columns)}")

    model.fit(X_train, y_train)

    print("Training complete.")

    return model


# ============================================================================
# MODEL EVALUATION
# ============================================================================

def evaluate_model(
    model: LogisticRegression,
    X_test: pd.DataFrame,
    y_test: np.ndarray
) -> Dict[str, Any]:
    """
    Evaluate model performance on test set.

    Args:
        model: Trained model
        X_test: Test feature matrix
        y_test: Test labels

    Returns:
        Dictionary of evaluation metrics
    """
    # Predict probabilities
    y_pred_proba = model.predict_proba(X_test)[:, 1]

    # Predict binary labels (using 0.5 threshold)
    y_pred = (y_pred_proba >= 0.5).astype(int)

    # Calculate metrics
    metrics = {
        'auc_roc': roc_auc_score(y_test, y_pred_proba),
        'brier_score': brier_score_loss(y_test, y_pred_proba),
        'precision': precision_score(y_test, y_pred, zero_division=0),
        'recall': recall_score(y_test, y_pred, zero_division=0),
    }

    # Additional metrics at top 10% and 20% risk thresholds
    n_top_10 = max(1, int(len(y_test) * 0.10))
    n_top_20 = max(1, int(len(y_test) * 0.20))

    # Sort by predicted PD (descending)
    risk_ordering = np.argsort(-y_pred_proba)

    # Top 10% riskiest
    top_10_mask = np.zeros_like(y_test, dtype=bool)
    top_10_mask[risk_ordering[:n_top_10]] = True
    metrics['precision_at_10'] = y_test[top_10_mask].mean()
    metrics['recall_at_10'] = (
        y_test[top_10_mask].sum() / y_test.sum()
        if y_test.sum() > 0 else 0.0
    )

    # Top 20% riskiest
    top_20_mask = np.zeros_like(y_test, dtype=bool)
    top_20_mask[risk_ordering[:n_top_20]] = True
    metrics['precision_at_20'] = y_test[top_20_mask].mean()
    metrics['recall_at_20'] = (
        y_test[top_20_mask].sum() / y_test.sum()
        if y_test.sum() > 0 else 0.0
    )

    # Confusion matrix (at 0.5 threshold)
    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
    metrics['true_negatives'] = int(tn)
    metrics['false_positives'] = int(fp)
    metrics['false_negatives'] = int(fn)
    metrics['true_positives'] = int(tp)

    return metrics


def print_evaluation_metrics(metrics: Dict[str, Any]):
    """Print evaluation metrics in a formatted way."""
    print("\n" + "=" * 80)
    print("MODEL EVALUATION METRICS")
    print("=" * 80)

    print("\nDiscrimination:")
    print(f"  AUC-ROC:         {metrics['auc_roc']:.4f}")
    print(f"  Brier Score:     {metrics['brier_score']:.4f}")

    print("\nCalibration (at 0.5 threshold):")
    print(f"  Precision:       {metrics['precision']:.4f}")
    print(f"  Recall:          {metrics['recall']:.4f}")

    print("\nRisk Ranking:")
    print(f"  Precision@10%:   {metrics['precision_at_10']:.4f}")
    print(f"  Recall@20%:      {metrics['recall_at_20']:.4f}")

    print("\nConfusion Matrix (at 0.5 threshold):")
    print(f"  True Negatives:  {metrics['true_negatives']}")
    print(f"  False Positives: {metrics['false_positives']}")
    print(f"  False Negatives: {metrics['false_negatives']}")
    print(f"  True Positives:  {metrics['true_positives']}")


def print_feature_importance(model: LogisticRegression, feature_names: List[str], X_train_stats: Dict[str, Dict[str, float]]):
    """Print feature importance based on coefficient magnitude."""
    print("\n" + "=" * 80)
    print("FEATURE IMPORTANCE (Coefficient Magnitude × Feature Range)")
    print("=" * 80)

    # Get coefficients
    coef = model.coef_[0]

    # Calculate importance as |coef| * feature_range
    # (This approximates the impact on PD across the feature's range)
    importance = []
    for i, name in enumerate(feature_names):
        feature_range = (
            X_train_stats[name]['max'] -
            X_train_stats[name]['min']
        )
        imp = abs(coef[i]) * feature_range
        importance.append((name, coef[i], imp))

    # Sort by importance
    importance.sort(key=lambda x: x[2], reverse=True)

    for name, coef, imp in importance:
        display_name = FEATURE_DISPLAY_NAMES.get(name, name)
        print(f"  {display_name:30s}:  {coef:+8.4f}  (importance: {imp:.4f})")


# ============================================================================
# MODEL ARTIFACTS PERSISTENCE
# ============================================================================

def save_model_artifacts(
    model: LogisticRegression,
    scaler: StandardScaler,
    metrics: Dict[str, Any],
    X_train: pd.DataFrame
):
    """
    Save all model artifacts to disk.

    Artifacts saved:
    - model.pkl: Trained LogisticRegression model
    - scaler.pkl: StandardScaler for feature scaling
    - model_metadata.json: Model version, config, coefficients, metrics

    Args:
        model: Trained model
        scaler: Fitted StandardScaler
        metrics: Evaluation metrics
        X_train: Training feature matrix (for statistics)
    """
    # Create artifacts directory
    os.makedirs(ARTIFACTS_DIR, exist_ok=True)

    # Save model
    with open(ARTIFACT_FILES['model'], 'wb') as f:
        pickle.dump(model, f)
    print(f"\n[OK] Model saved to: {ARTIFACT_FILES['model']}")

    # Save scaler
    with open(ARTIFACT_FILES['scaler'], 'wb') as f:
        pickle.dump(scaler, f)
    print(f"[OK] Scaler saved to: {ARTIFACT_FILES['scaler']}")

    # Calculate training feature statistics
    training_feature_stats = {}
    for feature in FEATURE_NAMES:
        training_feature_stats[feature] = {
            'mean': float(X_train[feature].mean()),
            'std': float(X_train[feature].std()),
            'min': float(X_train[feature].min()),
            'max': float(X_train[feature].max()),
        }

    # Prepare metadata
    metadata = {
        'model_name': MODEL_NAME,
        'model_version': MODEL_VERSION,
        'training_timestamp': datetime.now().isoformat(),
        'dataset': 'synthetic_loan_applications_v1.0',
        'features': {
            'names': FEATURE_NAMES,
            'display_names': [FEATURE_DISPLAY_NAMES.get(n, n) for n in FEATURE_NAMES],
            'statistics': training_feature_stats,
        },
        'hyperparameters': ModelConfig.LOGISTIC_REGRESSION_PARAMS,
        'coefficients': {
            FEATURE_NAMES[i]: float(model.coef_[0][i])
            for i in range(len(FEATURE_NAMES))
        },
        'intercept': float(model.intercept_[0]),
        'metrics': {
            k: (float(v) if isinstance(v, (np.floating, float)) else v)
            for k, v in metrics.items()
        },
    }

    # Save metadata
    with open(ARTIFACT_FILES['metadata'], 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"[OK] Metadata saved to: {ARTIFACT_FILES['metadata']}")


# ============================================================================
# MAIN TRAINING PIPELINE
# ============================================================================

def main():
    """Main training pipeline."""
    print("\n" + "*" * 80)
    print("RISK SCORING MODEL - TRAINING PIPELINE")
    print("*" * 80)

    # Step 1: Load data
    print("\n[1/6] Loading applications...")
    applications = load_applications()
    print(f"Loaded {len(applications)} applications")

    # Step 2: Filter for policy-passing applications
    print("\n[2/6] Filtering for policy-passing applications...")
    policy_passing = filter_policy_passing(applications)

    # Step 3: Generate labels
    print("\n[3/6] Generating default labels...")
    X, y = prepare_training_data(policy_passing)
    default_rate = y.mean()
    print(f"Label Statistics:")
    print(f"  Total: {len(y)}")
    print(f"  Defaults: {y.sum()} ({default_rate:.2%})")
    print(f"  Paid: {(1 - y).sum()} ({(1 - default_rate):.2%})")

    # Step 4: Train/test split
    print("\n[4/6] Splitting into train/test sets...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        train_size=ModelConfig.TRAIN_TEST_SPLIT,
        stratify=y,
        random_state=ModelConfig.RANDOM_STATE
    )
    print(f"Training set: {len(X_train)} applications")
    print(f"Test set:     {len(X_test)} applications")

    # Step 5: Train model
    print("\n[5/6] Training model...")

    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Convert back to DataFrame for column names
    X_train_scaled = pd.DataFrame(X_train_scaled, columns=FEATURE_NAMES)
    X_test_scaled = pd.DataFrame(X_test_scaled, columns=FEATURE_NAMES)

    model = train_model(X_train_scaled, y_train)

    # Step 6: Evaluate
    print("\n[6/6] Evaluating model...")
    metrics = evaluate_model(model, X_test_scaled, y_test)
    print_evaluation_metrics(metrics)

    # Calculate feature statistics from original (unscaled) training data
    X_train_stats = {}
    for feature in FEATURE_NAMES:
        X_train_stats[feature] = {
            'mean': float(X_train[feature].mean()),
            'std': float(X_train[feature].std()),
            'min': float(X_train[feature].min()),
            'max': float(X_train[feature].max()),
        }

    print_feature_importance(model, FEATURE_NAMES, X_train_stats)

    # Save artifacts
    print("\nSaving model artifacts...")
    save_model_artifacts(model, scaler, metrics, X_train)

    print("\n" + "*" * 80)
    print("TRAINING COMPLETE")
    print("*" * 80)
    print()


if __name__ == '__main__':
    main()
