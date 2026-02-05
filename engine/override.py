"""
Override and Escalation Module

Handles manual overrides of automated decisions and escalation workflows.
Tracks override reasons, approvers, and maintains audit trails.

Author: Decision Systems Engineering
"""

from enum import Enum
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime


# ============================================================================
# OVERRIDE TYPES
# ============================================================================

class OverrideType(Enum):
    """Types of decision overrides."""
    UPGRADE = "UPGRADE"          # REJECT -> REFER, REFER -> APPROVE, etc.
    DOWNGRADE = "DOWNGRADE"      # APPROVE -> REFER, REFER -> REJECT, etc.
    ESCALATION = "ESCALATION"    # Route to senior underwriter


class OverrideLevel(Enum):
    """Authorization levels for overrides."""
    UNDERWRITER = "UNDERWRITER"
    SENIOR_UNDERWRITER = "SENIOR_UNDERWRITER"
    CREDIT_COMMITTEE = "CREDIT_COMMITTEE"
    CHIEF_CREDIT_OFFICER = "CHIEF_CREDIT_OFFICER"


# ============================================================================
# OVERRIDE CONFIGURATION
# ============================================================================

class OverrideConfig:
    """
    Configuration for override rules and authorization levels.

    Defines which override types require which authorization levels.
    """

    # Override type to required authorization level mapping
    OVERRIDE_AUTHORIZATION = {
        OverrideType.UPGRADE: OverrideLevel.SENIOR_UNDERWRITER,
        OverrideType.DOWNGRADE: OverrideLevel.UNDERWRITER,
        OverrideType.ESCALATION: OverrideLevel.SENIOR_UNDERWRITER,
    }

    # Decision-specific override requirements
    # Keys: (original_decision, target_decision)
    # Values: required authorization level
    DECISION_OVERRIDE_REQUIREMENTS = {
        ("REJECT", "REFER"): OverrideLevel.SENIOR_UNDERWRITER,
        ("REJECT", "APPROVE"): OverrideLevel.CREDIT_COMMITTEE,
        ("REFER", "APPROVE"): OverrideLevel.UNDERWRITER,
        ("REFER", "REJECT"): OverrideLevel.UNDERWRITER,
        ("APPROVE", "REFER"): OverrideLevel.UNDERWRITER,
        ("APPROVE", "REJECT"): OverrideLevel.SENIOR_UNDERWRITER,
    }

    # Escalation conditions that auto-trigger escalation workflow
    AUTO_ESCALATE_CONDITIONS = [
        "VERY_HIGH_RISK_WITH_HIGH_EXPOSURE",
        "POLICY_OVERRIDE_REQUESTED",
        "EXCEPTIONAL_CIRCUMSTANCES",
    ]


# ============================================================================
# OVERRIDE RECORD
# ============================================================================

@dataclass
class OverrideRecord:
    """
    Record of a decision override.

    Tracks who overrode, why, and maintains audit trail.
    """
    original_decision: str
    override_type: OverrideType
    override_level: OverrideLevel
    override_reason: str
    overrider_id: str
    overrider_name: str
    timestamp: datetime = field(default_factory=datetime.now)
    additional_notes: Optional[str] = None
    approval_reference: Optional[str] = None  # Reference to approval document/system

    def to_dict(self) -> Dict[str, Any]:
        """Convert override record to dictionary."""
        return {
            'original_decision': self.original_decision,
            'override_type': self.override_type.value,
            'override_level': self.override_level.value,
            'override_reason': self.override_reason,
            'overrider_id': self.overrider_id,
            'overrider_name': self.overrider_name,
            'timestamp': self.timestamp.isoformat(),
            'additional_notes': self.additional_notes,
            'approval_reference': self.approval_reference,
        }


# ============================================================================
# ESCALATION RECORD
# ============================================================================

@dataclass
class EscalationRecord:
    """
    Record of an escalation event.

    Tracks escalation from one level to another.
    """
    escalation_reason: str
    escalation_level: OverrideLevel
    escalated_by: str
    escalated_by_name: str
    timestamp: datetime = field(default_factory=datetime.now)
    expected_resolution_time: Optional[datetime] = None
    status: str = "PENDING"  # PENDING, APPROVED, REJECTED
    resolution_notes: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert escalation record to dictionary."""
        return {
            'escalation_reason': self.escalation_reason,
            'escalation_level': self.escalation_level.value,
            'escalated_by': self.escalated_by,
            'escalated_by_name': self.escalated_by_name,
            'timestamp': self.timestamp.isoformat(),
            'expected_resolution_time': self.expected_resolution_time.isoformat() if self.expected_resolution_time else None,
            'status': self.status,
            'resolution_notes': self.resolution_notes,
        }


# ============================================================================
# OVERRIDE MANAGER
# ============================================================================

class OverrideManager:
    """
    Manages decision overrides and escalations.

    Provides functionality to:
    - Validate override requests
    - Check authorization requirements
    - Create override records
    - Track override history
    """

    def __init__(self, config: OverrideConfig = OverrideConfig()):
        """
        Initialize override manager.

        Args:
            config: Override configuration (optional, uses defaults)
        """
        self.config = config

    def get_required_authorization_level(
        self,
        original_decision: str,
        target_decision: str
    ) -> OverrideLevel:
        """
        Get the required authorization level for a decision override.

        Args:
            original_decision: The original automated decision
            target_decision: The target decision after override

        Returns:
            OverrideLevel: Required authorization level

        Raises:
            ValueError: If decisions are the same or invalid
        """
        if original_decision == target_decision:
            raise ValueError("Original and target decisions must be different")

        key = (original_decision, target_decision)
        if key in self.config.DECISION_OVERRIDE_REQUIREMENTS:
            return self.config.DECISION_OVERRIDE_REQUIREMENTS[key]

        # Default to senior underwriter for unspecified combinations
        return OverrideLevel.SENIOR_UNDERWRITER

    def determine_override_type(
        self,
        original_decision: str,
        target_decision: str
    ) -> OverrideType:
        """
        Determine the type of override based on decisions.

        Args:
            original_decision: The original automated decision
            target_decision: The target decision after override

        Returns:
            OverrideType: The type of override
        """
        # Define decision hierarchy (higher index = more favorable)
        decision_hierarchy = {
            "REJECT": 0,
            "REFER": 1,
            "ESCALATE": 2,
            "APPROVE": 3,
        }

        original_level = decision_hierarchy.get(original_decision, -1)
        target_level = decision_hierarchy.get(target_decision, -1)

        if target_level > original_level:
            return OverrideType.UPGRADE
        elif target_level < original_level:
            return OverrideType.DOWNGRADE
        else:
            # Same level but different decision (e.g., REFER -> ESCALATE)
            return OverrideType.ESCALATION

    def validate_override_authorization(
        self,
        user_level: OverrideLevel,
        required_level: OverrideLevel
    ) -> bool:
        """
        Validate if user has sufficient authorization for override.

        Args:
            user_level: User's authorization level
            required_level: Required authorization level for override

        Returns:
            bool: True if user is authorized, False otherwise
        """
        # Define authorization hierarchy (higher index = more authority)
        level_hierarchy = {
            OverrideLevel.UNDERWRITER: 0,
            OverrideLevel.SENIOR_UNDERWRITER: 1,
            OverrideLevel.CREDIT_COMMITTEE: 2,
            OverrideLevel.CHIEF_CREDIT_OFFICER: 3,
        }

        user_authority = level_hierarchy.get(user_level, -1)
        required_authority = level_hierarchy.get(required_level, 999)

        return user_authority >= required_authority

    def create_override(
        self,
        original_decision: str,
        target_decision: str,
        override_reason: str,
        overrider_id: str,
        overrider_name: str,
        overrider_level: OverrideLevel,
        additional_notes: Optional[str] = None,
        approval_reference: Optional[str] = None,
    ) -> OverrideRecord:
        """
        Create an override record.

        Args:
            original_decision: The original automated decision
            target_decision: The target decision after override
            override_reason: Reason for the override
            overrider_id: ID of the person performing the override
            overrider_name: Name of the person performing the override
            overrider_level: Authorization level of the overrider
            additional_notes: Additional notes (optional)
            approval_reference: Reference to approval document (optional)

        Returns:
            OverrideRecord: The created override record

        Raises:
            ValueError: If authorization is insufficient
        """
        # Determine override type
        override_type = self.determine_override_type(
            original_decision,
            target_decision
        )

        # Get required authorization
        required_level = self.get_required_authorization_level(
            original_decision,
            target_decision
        )

        # Validate authorization
        if not self.validate_override_authorization(overrider_level, required_level):
            raise ValueError(
                f"Insufficient authorization. Required: {required_level.value}, "
                f"Provided: {overrider_level.value}"
            )

        # Create override record
        record = OverrideRecord(
            original_decision=original_decision,
            override_type=override_type,
            override_level=overrider_level,
            override_reason=override_reason,
            overrider_id=overrider_id,
            overrider_name=overrider_name,
            additional_notes=additional_notes,
            approval_reference=approval_reference,
        )

        return record

    def create_escalation(
        self,
        escalation_reason: str,
        escalation_level: OverrideLevel,
        escalated_by: str,
        escalated_by_name: str,
        expected_resolution_time: Optional[datetime] = None,
    ) -> EscalationRecord:
        """
        Create an escalation record.

        Args:
            escalation_reason: Reason for escalation
            escalation_level: Level to escalate to
            escalated_by: ID of the person initiating escalation
            escalated_by_name: Name of the person initiating escalation
            expected_resolution_time: Expected resolution time (optional)

        Returns:
            EscalationRecord: The created escalation record
        """
        record = EscalationRecord(
            escalation_reason=escalation_reason,
            escalation_level=escalation_level,
            escalated_by=escalated_by,
            escalated_by_name=escalated_by_name,
            expected_resolution_time=expected_resolution_time,
        )

        return record


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

# Default instance for convenience
_default_manager = OverrideManager()


def get_required_authorization_level(
    original_decision: str,
    target_decision: str
) -> OverrideLevel:
    """Get required authorization level using default manager."""
    return _default_manager.get_required_authorization_level(
        original_decision,
        target_decision
    )


def validate_override_authorization(
    user_level: OverrideLevel,
    required_level: OverrideLevel
) -> bool:
    """Validate override authorization using default manager."""
    return _default_manager.validate_override_authorization(
        user_level,
        required_level
    )
