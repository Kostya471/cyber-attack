"""Human factor module for simulating human behavior in cyber attacks.

This package provides models for:
- User personality traits (UserPersonality)
- Human behavior simulation (HumanBehaviorSimulator)
- Phishing attack simulation (PhishingModel)
- Insider threat modeling (InsiderThreatModel)

Example:
    >>> from src.human_factor import PhishingModel
    >>> from src.models.personality import UserPersonality
    >>> from src.human_factor.behavior import HumanState
    >>> model = PhishingModel()
    >>> personality = UserPersonality(security_awareness=0.9)
    >>> state = HumanState(alertness=0.9, fatigue=0.1, stress=0.1)
    >>> # ... calculate click probability
"""

from src.human_factor.behavior import HumanBehaviorSimulator, HumanState
from src.human_factor.phishing import PhishingModel, PhishingEmail, PhishingOutcome
from src.human_factor.insider import (
    InsiderThreatModel,
    InsiderProfile,
    InsiderAttack,
    InsiderMetrics,
    MotivationType
)

__all__ = [
    # Behavior
    "HumanBehaviorSimulator",
    "HumanState",
    # Phishing
    "PhishingModel",
    "PhishingEmail",
    "PhishingOutcome",
    # Insider
    "InsiderThreatModel",
    "InsiderProfile",
    "InsiderAttack",
    "InsiderMetrics",
    "MotivationType",
]
