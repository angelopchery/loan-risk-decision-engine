"""
Exposure Band Assignment Module

Maps loan amounts and loan-to-income ratios to exposure bands for risk assessment.

Exposure bands segment applications based on financial loss potential, considering
both absolute loan amount and borrower's capacity to repay.

Author: Decision Systems Engineering
"""

from enum import Enum
from typing import Tuple, Dict, Any


# ============================================================================
# EXPOSURE BAND DEFINITIONS
# ============================================================================

class ExposureBand(Enum):
    """Exposure band classifications based on loan amount and LTI ratio."""
    VERY_LOW = "VERY_LOW"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    VERY_HIGH = "VERY_HIGH"


# ============================================================================
# EXPOSURE BAND CONFIGURATION
# ============================================================================

class ExposureBandConfig:
    """
    Configuration for exposure band thresholds.

    Exposure is assessed based on two dimensions:
    1. Absolute loan amount (potential loss magnitude)
    2. Loan-to-Income (LTI) ratio (borrower capacity)

    Both dimensions are considered in the final band assignment.
    """

    # Loan amount thresholds (USD)
    # These define absolute exposure levels
    VERY_LOW_MAX_AMOUNT = 5000      # $5,000
    LOW_MAX_AMOUNT = 15000          # $15,000
    MEDIUM_MAX_AMOUNT = 35000       # $35,000
    HIGH_MAX_AMOUNT = 50000         # $50,000
    # VERY_HIGH: > $50,000

    # Loan-to-Income (LTI) ratio thresholds
    # These define relative exposure based on borrower capacity
    VERY_LOW_MAX_LTI = 0.10        # 10% of annual income
    LOW_MAX_LTI = 0.20             # 20% of annual income
    MEDIUM_MAX_LTI = 0.30          # 30% of annual income
    HIGH_MAX_LTI = 0.50            # 50% of annual income
    # VERY_HIGH: > 50% of annual income

    # Band descriptions and interpretations
    BAND_DESCRIPTIONS = {
        ExposureBand.VERY_LOW: {
            'amount_range': 'Up to $5,000',
            'lti_range': 'Up to 10% of income',
            'interpretation': 'Minimal financial exposure',
            'loss_potential': 'Negligible',
            'typical_terms': 'Standard terms',
        },
        ExposureBand.LOW: {
            'amount_range': '$5,000 - $15,000',
            'lti_range': '10% - 20% of income',
            'interpretation': 'Low financial exposure',
            'loss_potential': 'Low',
            'typical_terms': 'Standard terms',
        },
        ExposureBand.MEDIUM: {
            'amount_range': '$15,000 - $35,000',
            'lti_range': '20% - 30% of income',
            'interpretation': 'Moderate financial exposure',
            'loss_potential': 'Moderate',
            'typical_terms': 'Standard terms, may verify income',
        },
        ExposureBand.HIGH: {
            'amount_range': '$35,000 - $50,000',
            'lti_range': '30% - 50% of income',
            'interpretation': 'High financial exposure',
            'loss_potential': 'High',
            'typical_terms': 'Enhanced verification, adjust pricing',
        },
        ExposureBand.VERY_HIGH: {
            'amount_range': 'Over $50,000',
            'lti_range': 'Over 50% of income',
            'interpretation': 'Very high financial exposure',
            'loss_potential': 'Very High',
            'typical_terms': 'Strict verification, higher pricing, or decline',
        },
    }


# ============================================================================
# EXPOSURE BAND ASSIGNMENT
# ============================================================================

class ExposureBandAssignment:
    """
    Assigns exposure bands based on loan amount and loan-to-income ratio.

    The assignment considers both dimensions:
    1. Absolute exposure (loan amount)
    2. Relative exposure (LTI ratio)

    The final band is the HIGHER (worse) of the two dimensions.
    This ensures conservative risk assessment.
    """

    def __init__(self, config: ExposureBandConfig = ExposureBandConfig()):
        """
        Initialize exposure band assignment.

        Args:
            config: Exposure band configuration (optional, uses defaults)
        """
        self.config = config

    def assign_amount_band(self, loan_amount: float) -> ExposureBand:
        """
        Assign exposure band based on loan amount only.

        Args:
            loan_amount: Loan amount in USD

        Returns:
            ExposureBand: The assigned exposure band based on amount

        Raises:
            ValueError: If loan_amount is negative
        """
        if loan_amount < 0:
            raise ValueError(f"Loan amount cannot be negative, got {loan_amount}")

        if loan_amount < self.config.VERY_LOW_MAX_AMOUNT:
            return ExposureBand.VERY_LOW
        elif loan_amount < self.config.LOW_MAX_AMOUNT:
            return ExposureBand.LOW
        elif loan_amount < self.config.MEDIUM_MAX_AMOUNT:
            return ExposureBand.MEDIUM
        elif loan_amount < self.config.HIGH_MAX_AMOUNT:
            return ExposureBand.HIGH
        else:
            return ExposureBand.VERY_HIGH

    def assign_lti_band(self, lti_ratio: float) -> ExposureBand:
        """
        Assign exposure band based on loan-to-income ratio only.

        Args:
            lti_ratio: Loan-to-Income ratio (loan_amount / annual_income)

        Returns:
            ExposureBand: The assigned exposure band based on LTI

        Raises:
            ValueError: If lti_ratio is negative
        """
        if lti_ratio < 0:
            raise ValueError(f"LTI ratio cannot be negative, got {lti_ratio}")

        if lti_ratio < self.config.VERY_LOW_MAX_LTI:
            return ExposureBand.VERY_LOW
        elif lti_ratio < self.config.LOW_MAX_LTI:
            return ExposureBand.LOW
        elif lti_ratio < self.config.MEDIUM_MAX_LTI:
            return ExposureBand.MEDIUM
        elif lti_ratio < self.config.HIGH_MAX_LTI:
            return ExposureBand.HIGH
        else:
            return ExposureBand.VERY_HIGH

    def assign_exposure_band(
        self,
        loan_amount: float,
        annual_income: float
    ) -> ExposureBand:
        """
        Assign exposure band considering both amount and LTI ratio.

        The final band is the HIGHER (more conservative) of the two dimensions.
        This ensures we consider both absolute loss potential and borrower capacity.

        Args:
            loan_amount: Loan amount in USD
            annual_income: Borrower's annual income in USD

        Returns:
            ExposureBand: The assigned exposure band

        Raises:
            ValueError: If inputs are invalid
        """
        # Validate inputs
        if loan_amount < 0:
            raise ValueError(f"Loan amount cannot be negative, got {loan_amount}")
        if annual_income <= 0:
            raise ValueError(f"Annual income must be positive, got {annual_income}")

        # Calculate LTI ratio
        lti_ratio = loan_amount / annual_income

        # Get band from each dimension
        amount_band = self.assign_amount_band(loan_amount)
        lti_band = self.assign_lti_band(lti_ratio)

        # Return the more conservative (higher) band
        # Create an ordering for comparison
        band_order = {
            ExposureBand.VERY_LOW: 0,
            ExposureBand.LOW: 1,
            ExposureBand.MEDIUM: 2,
            ExposureBand.HIGH: 3,
            ExposureBand.VERY_HIGH: 4,
        }

        if band_order[amount_band] >= band_order[lti_band]:
            return amount_band
        else:
            return lti_band

    def get_band_info(self, exposure_band: ExposureBand) -> dict:
        """
        Get detailed information about an exposure band.

        Args:
            exposure_band: The exposure band to query

        Returns:
            dict: Band description and interpretation
        """
        return self.config.BAND_DESCRIPTIONS.get(exposure_band, {})

    def assign_with_explanation(
        self,
        loan_amount: float,
        annual_income: float
    ) -> Tuple[ExposureBand, dict]:
        """
        Assign exposure band and provide detailed explanation.

        Args:
            loan_amount: Loan amount in USD
            annual_income: Borrower's annual income in USD

        Returns:
            Tuple[ExposureBand, dict]: Exposure band and explanation dictionary
        """
        exposure_band = self.assign_exposure_band(loan_amount, annual_income)
        band_info = self.get_band_info(exposure_band)

        lti_ratio = loan_amount / annual_income

        explanation = {
            'loan_amount': loan_amount,
            'annual_income': annual_income,
            'lti_ratio': lti_ratio,
            'lti_percentage': lti_ratio * 100,
            'exposure_band': exposure_band.value,
            'amount_range': band_info.get('amount_range', 'Unknown'),
            'lti_range': band_info.get('lti_range', 'Unknown'),
            'interpretation': band_info.get('interpretation', 'Unknown'),
            'loss_potential': band_info.get('loss_potential', 'Unknown'),
            'typical_terms': band_info.get('typical_terms', 'Unknown'),
        }

        return exposure_band, explanation


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

# Default instance for convenience
_default_assignment = ExposureBandAssignment()


def assign_exposure_band(loan_amount: float, annual_income: float) -> ExposureBand:
    """
    Assign exposure band using default configuration.

    Args:
        loan_amount: Loan amount in USD
        annual_income: Borrower's annual income in USD

    Returns:
        ExposureBand: The assigned exposure band
    """
    return _default_assignment.assign_exposure_band(loan_amount, annual_income)


def assign_exposure_band_with_explanation(
    loan_amount: float,
    annual_income: float
) -> Tuple[ExposureBand, dict]:
    """
    Assign exposure band with explanation using default configuration.

    Args:
        loan_amount: Loan amount in USD
        annual_income: Borrower's annual income in USD

    Returns:
        Tuple[ExposureBand, dict]: Exposure band and explanation dictionary
    """
    return _default_assignment.assign_with_explanation(loan_amount, annual_income)
