"""
Risk Band Assignment Module

Maps Probability of Default (PD) to discrete risk bands for decision routing.

Risk bands segment applications into categories for downstream decision logic,
ensuring consistent treatment based on predicted default probability.

Author: Decision Systems Engineering
"""

from enum import Enum
from typing import Tuple


# ============================================================================
# RISK BAND DEFINITIONS
# ============================================================================

class RiskBand(Enum):
    """Risk band classifications based on Probability of Default."""
    VERY_LOW = "VERY_LOW"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    VERY_HIGH = "VERY_HIGH"


# ============================================================================
# RISK BAND CONFIGURATION
# ============================================================================

class RiskBandConfig:
    """
    Configuration for risk band thresholds.

    Each band is defined by an upper bound (exclusive) for PD.
    Bands are evaluated in order, so the first matching band is assigned.
    """

    # PD thresholds (exclusive upper bounds)
    VERY_LOW_MAX_PD = 0.02      # 2%
    LOW_MAX_PD = 0.05           # 5%
    MEDIUM_MAX_PD = 0.10        # 10%
    HIGH_MAX_PD = 0.20          # 20%
    # VERY_HIGH: PD >= HIGH_MAX_PD

    # Band descriptions and interpretations
    BAND_DESCRIPTIONS = {
        RiskBand.VERY_LOW: {
            'pd_range': '0.00% - 2.00%',
            'interpretation': 'Exceptional credit quality',
            'typical_outcome': 'APPROVE (standard terms)',
            'monitoring': 'Standard monitoring',
        },
        RiskBand.LOW: {
            'pd_range': '2.00% - 5.00%',
            'interpretation': 'Good credit quality',
            'typical_outcome': 'APPROVE (standard terms)',
            'monitoring': 'Standard monitoring',
        },
        RiskBand.MEDIUM: {
            'pd_range': '5.00% - 10.00%',
            'interpretation': 'Acceptable credit quality',
            'typical_outcome': 'APPROVE (may adjust pricing/terms)',
            'monitoring': 'Enhanced monitoring',
        },
        RiskBand.HIGH: {
            'pd_range': '10.00% - 20.00%',
            'interpretation': 'Elevated credit risk',
            'typical_outcome': 'REFER or decline',
            'monitoring': 'Close monitoring required',
        },
        RiskBand.VERY_HIGH: {
            'pd_range': '20.00%+',
            'interpretation': 'Unacceptable credit risk',
            'typical_outcome': 'REJECT',
            'monitoring': 'Not recommended',
        },
    }


# ============================================================================
# RISK BAND ASSIGNMENT
# ============================================================================

class RiskBandAssignment:
    """
    Assigns risk bands based on Probability of Default.

    The assignment is deterministic: the same PD always maps to the same band.
    """

    def __init__(self, config: RiskBandConfig = RiskBandConfig()):
        """
        Initialize risk band assignment.

        Args:
            config: Risk band configuration (optional, uses defaults)
        """
        self.config = config

    def assign_risk_band(self, pd: float) -> RiskBand:
        """
        Assign a risk band based on Probability of Default.

        Args:
            pd: Probability of Default (0.0 to 1.0)

        Returns:
            RiskBand: The assigned risk band

        Raises:
            ValueError: If PD is outside valid range [0.0, 1.0]
        """
        # Validate input
        if not 0.0 <= pd <= 1.0:
            raise ValueError(f"PD must be between 0.0 and 1.0, got {pd}")

        # Assign band based on thresholds
        if pd < self.config.VERY_LOW_MAX_PD:
            return RiskBand.VERY_LOW
        elif pd < self.config.LOW_MAX_PD:
            return RiskBand.LOW
        elif pd < self.config.MEDIUM_MAX_PD:
            return RiskBand.MEDIUM
        elif pd < self.config.HIGH_MAX_PD:
            return RiskBand.HIGH
        else:
            return RiskBand.VERY_HIGH

    def get_band_info(self, risk_band: RiskBand) -> dict:
        """
        Get detailed information about a risk band.

        Args:
            risk_band: The risk band to query

        Returns:
            dict: Band description and interpretation
        """
        return self.config.BAND_DESCRIPTIONS.get(risk_band, {})

    def assign_with_explanation(self, pd: float) -> Tuple[RiskBand, dict]:
        """
        Assign risk band and provide detailed explanation.

        Args:
            pd: Probability of Default (0.0 to 1.0)

        Returns:
            Tuple[RiskBand, dict]: Risk band and explanation dictionary
        """
        risk_band = self.assign_risk_band(pd)
        band_info = self.get_band_info(risk_band)

        explanation = {
            'pd': pd,
            'pd_percentage': pd * 100,
            'risk_band': risk_band.value,
            'pd_range': band_info.get('pd_range', 'Unknown'),
            'interpretation': band_info.get('interpretation', 'Unknown'),
            'typical_outcome': band_info.get('typical_outcome', 'Unknown'),
            'monitoring': band_info.get('monitoring', 'Unknown'),
        }

        return risk_band, explanation


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

# Default instance for convenience
_default_assignment = RiskBandAssignment()


def assign_risk_band(pd: float) -> RiskBand:
    """
    Assign risk band using default configuration.

    Args:
        pd: Probability of Default (0.0 to 1.0)

    Returns:
        RiskBand: The assigned risk band
    """
    return _default_assignment.assign_risk_band(pd)


def assign_risk_band_with_explanation(pd: float) -> Tuple[RiskBand, dict]:
    """
    Assign risk band with explanation using default configuration.

    Args:
        pd: Probability of Default (0.0 to 1.0)

    Returns:
        Tuple[RiskBand, dict]: Risk band and explanation dictionary
    """
    return _default_assignment.assign_with_explanation(pd)
