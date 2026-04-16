"""Phishing model for simulating phishing attack success probability.

This module provides the PhishingModel class that calculates the probability
of a user clicking on a phishing email based on multiple factors:
- Email characteristics (sophistication, sender credibility, urgency, relevance)
- User personality traits
- User cognitive state
- Context factors

Final formula:
P_click = email_score*0.35 + personality_score*0.25 + state_score*0.25 + context_score*0.15
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, Any, Optional, List

from src.models.personality import UserPersonality
from src.human_factor.behavior import HumanState
from src.simulator.beta_distribution import BetaDistribution


@dataclass
class PhishingEmail:
    """Represents a phishing email's characteristics.

    Attributes:
        sophistication: How sophisticated the phishing email is [0.0, 1.0]
        sender_credibility: How credible the sender appears [0.0, 1.0]
        urgency: How urgent the email's message is [0.0, 1.0]
        relevance: How relevant the email is to the user [0.0, 1.0]
    """

    sophistication: float = 0.5
    sender_credibility: float = 0.5
    urgency: float = 0.5
    relevance: float = 0.5

    def __post_init__(self) -> None:
        """Validate all email characteristics are in range [0.0, 1.0]."""
        for name in ["sophistication", "sender_credibility", "urgency", "relevance"]:
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be in range [0.0, 1.0], got {value}")


@dataclass
class PhishingOutcome:
    """Result of a phishing simulation.

    Attributes:
        clicked: Whether the user clicked on the phishing email
        click_probability: The calculated probability of clicking
        trials: Number of Monte Carlo trials run
    """

    clicked: bool
    click_probability: float
    trials: int


class PhishingModel:
    """Model for calculating phishing click probability.

    Uses a weighted formula combining email, personality, state, and context scores.
    Supports Monte Carlo simulation using BetaDistribution.

    Example:
        >>> email = PhishingEmail(sophistication=0.8, urgency=0.9)
        >>> personality = UserPersonality(security_awareness=0.9)
        >>> state = HumanState(alertness=0.9, fatigue=0.1, stress=0.1)
        >>> model = PhishingModel()
        >>> outcome = model.simulate_phishing_response(email, personality, state)
        >>> print(outcome.click_probability)
    """

    def __init__(self) -> None:
        """Initialize the phishing model."""
        pass

    def calculate_click_probability(
        self,
        email: PhishingEmail,
        personality: UserPersonality,
        state: HumanState,
        context: Optional[Dict[str, Any]] = None
    ) -> float:
        """Calculate the probability of clicking on a phishing email.

        Formula:
        P_click = email_score*0.35 + personality_score*0.25 + state_score*0.25 + context_score*0.15

        Where:
        - email_score = sophistication*0.4 + sender_credibility*0.3 + urgency*0.2 + relevance*0.1
        - personality_score = curiosity*0.3 + (1-awareness)*0.3 + authority*urgency*0.2 + openness*0.2
        - state_score = (1-alertness)*0.4 + fatigue*0.3 + stress*0.3
        - context_score = deadline_pressure*0.2 + (hour>16)*0.1

        Args:
            email: Phishing email characteristics
            personality: User personality traits
            state: Current human cognitive state
            context: Optional context (e.g., deadline_pressure, hour)

        Returns:
            Probability of clicking [0.05, 0.95]
        """
        context = context or {}

        # Calculate component scores
        email_score = self._calculate_email_score(email)
        personality_score = self._calculate_personality_score(personality, email)
        state_score = self._calculate_state_score(state)
        context_score = self._calculate_context_score(context)

        # Calculate final probability
        p_click = (
            email_score * 0.35 +
            personality_score * 0.25 +
            state_score * 0.25 +
            context_score * 0.15
        )

        # Clamp to [0.05, 0.95] range
        return max(0.05, min(0.95, p_click))

    def _calculate_email_score(self, email: PhishingEmail) -> float:
        """Calculate email characteristic score.

        Formula: sophistication*0.4 + sender_credibility*0.3 + urgency*0.2 + relevance*0.1

        Args:
            email: Phishing email

        Returns:
            Email score [0.0, 1.0]
        """
        return (
            email.sophistication * 0.4 +
            email.sender_credibility * 0.3 +
            email.urgency * 0.2 +
            email.relevance * 0.1
        )

    def _calculate_personality_score(
        self,
        personality: UserPersonality,
        email: PhishingEmail
    ) -> float:
        """Calculate personality-based score.

        Formula: curiosity*0.3 + (1-awareness)*0.3 + authority*urgency*0.2 + openness*0.2

        Args:
            personality: User personality
            email: Phishing email (for urgency factor)

        Returns:
            Personality score [0.0, 1.0]
        """
        authority_urgency = personality.authority_compliance * email.urgency

        return (
            personality.curiosity * 0.3 +
            (1.0 - personality.security_awareness) * 0.3 +
            authority_urgency * 0.2 +
            personality.openness * 0.2
        )

    def _calculate_state_score(self, state: HumanState) -> float:
        """Calculate cognitive state-based score.

        Formula: (1-alertness)*0.4 + fatigue*0.3 + stress*0.3

        Args:
            state: Human cognitive state

        Returns:
            State score [0.0, 1.0]
        """
        return (
            (1.0 - state.alertness) * 0.4 +
            state.fatigue * 0.3 +
            state.stress * 0.3
        )

    def _calculate_context_score(self, context: Dict[str, Any]) -> float:
        """Calculate context-based score.

        Formula: deadline_pressure*0.2 + (hour>16)*0.1

        Args:
            context: Context dictionary with optional hour and deadline_pressure

        Returns:
            Context score [0.0, 1.0]
        """
        score = 0.0

        if context.get("deadline_pressure", False):
            score += 0.2

        hour = context.get("hour", 12)
        if hour > 16:
            score += 0.1

        return score

    def simulate_phishing_response(
        self,
        email: PhishingEmail,
        personality: UserPersonality,
        state: HumanState,
        context: Optional[Dict[str, Any]] = None,
        n_trials: int = 1
    ) -> PhishingOutcome:
        """Simulate phishing response using Monte Carlo.

        Uses BetaDistribution for sampling when n_trials > 1.

        Args:
            email: Phishing email characteristics
            personality: User personality traits
            state: Current human cognitive state
            context: Optional context dictionary
            n_trials: Number of Monte Carlo trials (default 1)

        Returns:
            PhishingOutcome with click result and probability
        """
        click_prob = self.calculate_click_probability(email, personality, state, context)

        if n_trials <= 1:
            # Single trial - simple random check
            clicked = random.random() < click_prob
        else:
            # Monte Carlo with BetaDistribution
            # Map probability to Beta distribution parameters
            # Higher probability -> higher alpha relative to beta
            alpha = click_prob * 10 + 1
            beta_param = (1.0 - click_prob) * 10 + 1

            beta_dist = BetaDistribution(alpha, beta_param)

            # Run trials
            clicks = 0
            for _ in range(n_trials):
                sample = beta_dist.sample()
                if random.random() < sample:
                    clicks += 1

            clicked = clicks > n_trials // 2

        return PhishingOutcome(
            clicked=clicked,
            click_probability=click_prob,
            trials=n_trials
        )

    def compare_awareness_levels(
        self,
        email: PhishingEmail,
        state: HumanState,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, float]:
        """Compare click probability for high vs low awareness users.

        Args:
            email: Phishing email characteristics
            state: Human cognitive state
            context: Optional context

        Returns:
            Dictionary with high_awareness and low_awareness probabilities
        """
        high_awareness = UserPersonality(security_awareness=0.9, click_tendency=0.1)
        low_awareness = UserPersonality(security_awareness=0.2, click_tendency=0.8)

        high_prob = self.calculate_click_probability(email, high_awareness, state, context)
        low_prob = self.calculate_click_probability(email, low_awareness, state, context)

        return {
            "high_awareness": high_prob,
            "low_awareness": low_prob
        }
