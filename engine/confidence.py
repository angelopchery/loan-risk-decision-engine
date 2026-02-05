"""
Decision Confidence Estimation Module

Computes confidence scores for model predictions based on the certainty
of the Probability of Default estimate.

Confidence is derived from the distance of the PD from the decision boundary:
- Higher confidence when PD is close to 0.0 or 1.0 (certain predictions)
- Lower confidence when PD is close to 0.5 (uncertain predictions)

Author: Decision Systems Engineering
"""

from enum import Enum
from typing import Tuple
import math


# ============================================================================
# CONFIDENCE BAND DEFINITIONS
# ============================================================================

class ConfidenceBand(Enum):
    """Confidence band classifications."""
    VERY_HIGH = "VERY_HIGH"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    VERY_LOW = "VERY_LOW"


# ============================================================================
# CONFIDENCE CONFIGURATION
# ============================================================================

class ConfidenceConfig:
    """
    Configuration for confidence estimation.

    Confidence is calculated as: 2 * |PD - 0.5|
    This gives:
    - Confidence = 1.0 when PD = 0.0 or PD = 1.0 (maximum certainty)
    - Confidence = 0.0 when PD = 0.5 (maximum uncertainty)
    """

    # Confidence thresholds (exclusive lower bounds for band assignment)
    VERY_LOW_MIN = 0.00
    LOW_MIN = 0.20
    MEDIUM_MIN = 0.40
    HIGH_MIN = 0.60
    VERY_HIGH_MIN = 0.80

    # Band descriptions and interpretations
    BAND_DESCRIPTIONS = {
        ConfidenceBand.VERY_HIGH: {
            'range': '80% - 100%',
            'interpretation': 'Model is highly certain',
            'pd_range': 'Very close to 0% or 100%',
            'recommended_action': 'Automated decision appropriate',
        },
        ConfidenceBand.HIGH: {
            'range': '60% - 80%',
            'interpretation': 'Model is confident',
            'pd_range': 'Moderately close to 0% or 100%',
            'recommended_action': 'Automated decision appropriate',
        },
        ConfidenceBand.MEDIUM: {
            'range': '40% - 60%',
            'interpretation': 'Model has moderate certainty',
            'pd_range': 'Mid-range probability',
            'recommended_action': 'Automated decision acceptable, may review',
        },
        ConfidenceBand.LOW: {
            'range': '20% - 40%',
            'interpretation': 'Model has low certainty',
            'pd_range': 'Approaching decision boundary',
            'recommended_action': 'Consider manual review',
        },
        ConfidenceBand.VERY_LOW: {
            'range': '0% - 20%',
            'interpretation': 'Model is uncertain',
            'pd_range': 'Very close to decision boundary (50%)',
            'recommended_action': 'Manual review recommended',
        },
    }


# ============================================================================
# CONFIDENCE CALCULATION
# ============================================================================

class ConfidenceEstimator:
    """
    Estimates confidence in model predictions.

    For logistic regression, confidence is derived from the distance of
    the predicted probability from the decision boundary (0.5).
    """

    def __init__(self, config: ConfidenceConfig = ConfidenceConfig()):
        """
        Initialize confidence estimator.

        Args:
            config: Confidence configuration (optional, uses defaults)
        """
        self.config = config

    def calculate_confidence(self, pd: float) -> float:
        """
        Calculate confidence score based on Probability of Default.

        Confidence is calculated as: 2 * |PD - 0.5|

        This formula gives:
        - 1.0 when PD = 0.0 (certain non-default)
        - 1.0 when PD = 1.0 (certain default)
        - 0.0 when PD = 0.5 (maximum uncertainty at decision boundary)

        Args:
            pd: Probability of Default (0.0 to 1.0)

        Returns:
            float: Confidence score (0.0 to 1.0)

        Raises:
            ValueError: If PD is outside valid range [0.0, 1.0]
        """
        if not 0.0 <= pd <= 1.0:
            raise ValueError(f"PD must be between 0.0 and 1.0, got {pd}")

        # Calculate distance from decision boundary
        distance_from_boundary = abs(pd - 0.5)

        # Convert to confidence: 2x distance
        # Distance 0.5 (certain) -> Confidence 1.0
        # Distance 0.0 (boundary) -> Confidence 0.0
        confidence = 2.0 * distance_from_boundary

        return float(confidence)

    def assign_confidence_band(self, confidence: float) -> ConfidenceBand:
        """
        Assign confidence band based on confidence score.

        Args:
            confidence: Confidence score (0.0 to 1.0)

        Returns:
            ConfidenceBand: The assigned confidence band

        Raises:
            ValueError: If confidence is outside valid range [0.0, 1.0]
        """
        if not 0.0 <= confidence <= 1.0:
            raise ValueError(f"Confidence must be between 0.0 and 1.0, got {confidence}")

        # Small epsilon to handle floating point precision issues
        epsilon = 1e-9

        # Assign band based on thresholds (check from highest to lowest)
        if confidence >= self.config.VERY_HIGH_MIN - epsilon:
            return ConfidenceBand.VERY_HIGH
        elif confidence >= self.config.HIGH_MIN - epsilon:
            return ConfidenceBand.HIGH
        elif confidence >= self.config.MEDIUM_MIN - epsilon:
            return ConfidenceBand.MEDIUM
        elif confidence >= self.config.LOW_MIN - epsilon:
            return ConfidenceBand.LOW
        else:
            return ConfidenceBand.VERY_LOW

    def get_band_info(self, confidence_band: ConfidenceBand) -> dict:
        """
        Get detailed information about a confidence band.

        Args:
            confidence_band: The confidence band to query

        Returns:
            dict: Band description and interpretation
        """
        return self.config.BAND_DESCRIPTIONS.get(confidence_band, {})

    def estimate_with_explanation(
        self,
        pd: float
    ) -> Tuple[float, ConfidenceBand, dict]:
        """
        Estimate confidence and provide detailed explanation.

        Args:
            pd: Probability of Default (0.0 to 1.0)

        Returns:
            Tuple[float, ConfidenceBand, dict]: Confidence score, band, and explanation
        """
        confidence = self.calculate_confidence(pd)
        confidence_band = self.assign_confidence_band(confidence)
        band_info = self.get_band_info(confidence_band)

        explanation = {
            'pd': pd,
            'pd_percentage': pd * 100,
            'confidence': confidence,
            'confidence_percentage': confidence * 100,
            'confidence_band': confidence_band.value,
            'confidence_range': band_info.get('range', 'Unknown'),
            'interpretation': band_info.get('interpretation', 'Unknown'),
            'pd_range': band_info.get('pd_range', 'Unknown'),
            'recommended_action': band_info.get('recommended_action', 'Unknown'),
            'distance_from_boundary': abs(pd - 0.5),
        }

        return confidence, confidence_band, explanation


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

# Default instance for convenience
_default_estimator = ConfidenceEstimator()


def calculate_confidence(pd: float) -> float:
    """
    Calculate confidence score using default configuration.

    Args:
        pd: Probability of Default (0.0 to 1.0)

    Returns:
        float: Confidence score (0.0 to 1.0)
    """
    return _default_estimator.calculate_confidence(pd)


def assign_confidence_band(confidence: float) -> ConfidenceBand:
    """
    Assign confidence band using default configuration.

    Args:
        confidence: Confidence score (0.0 to 1.0)

    Returns:
        ConfidenceBand: The assigned confidence band
    """
    return _default_estimator.assign_confidence_band(confidence)


def estimate_confidence_with_explanation(
    pd: float
) -> Tuple[float, ConfidenceBand, dict]:
    """
    Estimate confidence with explanation using default configuration.

    Args:
        pd: Probability of Default (0.0 to 1.0)

    Returns:
        Tuple[float, ConfidenceBand, dict]: Confidence score, band, and explanation
    """
    return _default_estimator.estimate_with_explanation(pd)
