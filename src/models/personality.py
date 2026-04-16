"""User personality model for human factor simulation.

This module provides the UserPersonality dataclass with 10 personality traits:
- Big Five: openness, conscientiousness, extraversion, agreeableness, neuroticism
- Security-specific: security_awareness, risk_tolerance, click_tendency, curiosity, authority_compliance

All traits are validated to be in the range [0.0, 1.0].
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import Dict, Any


@dataclass
class UserPersonality:
    """Dataclass representing a user's personality profile.

    Contains 10 personality traits, all normalized to [0.0, 1.0]:
    - Big Five traits: openness, conscientiousness, extraversion, agreeableness, neuroticism
    - Security-specific traits: security_awareness, risk_tolerance, click_tendency, curiosity, authority_compliance

    Attributes:
        openness: Openness to new experiences and ideas [0.0, 1.0]
        conscientiousness: Self-discipline and organization [0.0, 1.0]
        extraversion: Sociability and assertiveness [0.0, 1.0]
        agreeableness: Cooperation and trust [0.0, 1.0]
        neuroticism: Emotional instability [0.0, 1.0]
        security_awareness: Awareness of security threats [0.0, 1.0]
        risk_tolerance: Willingness to take risks [0.0, 1.0]
        click_tendency: Tendency to click on unknown links [0.0, 1.0]
        curiosity: General curiosity level [0.0, 1.0]
        authority_compliance: Tendency to comply with authority [0.0, 1.0]

    Example:
        >>> personality = UserPersonality(security_awareness=0.8, click_tendency=0.2)
        >>> print(personality.security_awareness)
        0.8
    """

    openness: float = 0.5
    conscientiousness: float = 0.5
    extraversion: float = 0.5
    agreeableness: float = 0.5
    neuroticism: float = 0.5
    security_awareness: float = 0.5
    risk_tolerance: float = 0.5
    click_tendency: float = 0.5
    curiosity: float = 0.5
    authority_compliance: float = 0.5

    def __post_init__(self) -> None:
        """Validate all personality traits are in range [0.0, 1.0]."""
        self._validate_trait("openness", self.openness)
        self._validate_trait("conscientiousness", self.conscientiousness)
        self._validate_trait("extraversion", self.extraversion)
        self._validate_trait("agreeableness", self.agreeableness)
        self._validate_trait("neuroticism", self.neuroticism)
        self._validate_trait("security_awareness", self.security_awareness)
        self._validate_trait("risk_tolerance", self.risk_tolerance)
        self._validate_trait("click_tendency", self.click_tendency)
        self._validate_trait("curiosity", self.curiosity)
        self._validate_trait("authority_compliance", self.authority_compliance)

    @staticmethod
    def _validate_trait(name: str, value: float) -> None:
        """Validate a single trait is in range [0.0, 1.0].

        Args:
            name: Name of the trait
            value: Value to validate

        Raises:
            ValueError: If value is not in range [0.0, 1.0]
        """
        if not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a number, got {type(value).__name__}")
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be in range [0.0, 1.0], got {value}")

    def to_dict(self) -> Dict[str, float]:
        """Convert personality to dictionary.

        Returns:
            Dictionary with all 10 trait names as keys and their values
        """
        return asdict(self)

    def to_json(self) -> str:
        """Serialize personality to JSON string.

        Returns:
            JSON string representation of the personality
        """
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> UserPersonality:
        """Create personality from dictionary.

        Args:
            data: Dictionary with trait names and values

        Returns:
            New UserPersonality instance

        Raises:
            ValueError: If any trait value is invalid
        """
        # Filter to only known traits
        valid_traits = {
            "openness", "conscientiousness", "extraversion", "agreeableness",
            "neuroticism", "security_awareness", "risk_tolerance", "click_tendency",
            "curiosity", "authority_compliance"
        }
        filtered_data = {k: v for k, v in data.items() if k in valid_traits}
        return cls(**filtered_data)

    @classmethod
    def from_json(cls, json_str: str) -> UserPersonality:
        """Deserialize personality from JSON string.

        Args:
            json_str: JSON string with trait values

        Returns:
            New UserPersonality instance

        Raises:
            ValueError: If JSON is invalid or trait values are invalid
        """
        data = json.loads(json_str)
        return cls.from_dict(data)

    @classmethod
    def create_balanced(cls) -> UserPersonality:
        """Create a balanced personality with all traits at 0.5.

        Returns:
            New UserPersonality with default values
        """
        return cls()

    @classmethod
    def create_security_conscious(cls) -> UserPersonality:
        """Create a security-conscious personality.

        Returns:
            UserPersonality with high security awareness
        """
        return cls(
            security_awareness=0.9,
            click_tendency=0.1,
            curiosity=0.6,
            authority_compliance=0.5,
            openness=0.6,
            risk_tolerance=0.2
        )

    @classmethod
    def create_risky_user(cls) -> UserPersonality:
        """Create a risky user personality.

        Returns:
            UserPersonality with high risk tolerance
        """
        return cls(
            security_awareness=0.2,
            click_tendency=0.8,
            curiosity=0.9,
            authority_compliance=0.8,
            openness=0.8,
            risk_tolerance=0.9
        )
