"""Insider threat model for simulating insider attack probability and detection.

This module provides the InsiderThreatModel class that models insider threats
with different motivation types and calculates detection probability.

Detection formula:
P_detect = baseline_deviation*0.3 + data_volume*0.3 + time_anomaly*0.2 + dlp_trigger*0.2
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Any, Optional, List


class MotivationType(Enum):
    """Types of insider motivation."""

    FINANCIAL = "financial"
    REVENGE = "revenge"
    IDEOLOGY = "ideology"
    COERCION = "coercion"


@dataclass
class InsiderProfile:
    """Profile of an insider threat.

    Attributes:
        motivation_type: Type of motivation
        grievance_level: Level of grievance (for revenge) [0.0, 1.0]
        financial_pressure: Financial pressure level [0.0, 1.0]
        privileged: Whether the insider has privileged access
    """

    motivation_type: MotivationType
    grievance_level: float = 0.5
    financial_pressure: float = 0.5
    privileged: bool = False

    def __post_init__(self) -> None:
        """Validate profile values."""
        if not 0.0 <= self.grievance_level <= 1.0:
            raise ValueError("grievance_level must be in [0.0, 1.0]")
        if not 0.0 <= self.financial_pressure <= 1.0:
            raise ValueError("financial_pressure must be in [0.0, 1.0]")


@dataclass
class InsiderAttack:
    """Represents an insider attack attempt.

    Attributes:
        attack_type: Type of attack (data_exfiltration, privilege_abuse)
        motivation: Motivation type
        data_volume: Volume of data involved [0.0, 1.0]
        detected: Whether the attack was detected
        detection_probability: Probability of detection
    """

    attack_type: str
    motivation: MotivationType
    data_volume: float
    detected: bool
    detection_probability: float


@dataclass
class InsiderMetrics:
    """Metrics for insider threat simulation.

    Attributes:
        success_rate: Probability of successful attack
        detection_rate: Probability of detection
        avg_damage: Average damage estimate [0.0, 1.0]
    """

    success_rate: float
    detection_rate: float
    avg_damage: float


class InsiderThreatModel:
    """Model for insider threat simulation.

    Supports different motivation types and calculates detection probability.

    Example:
        >>> model = InsiderThreatModel()
        >>> profile = InsiderProfile(motivation_type=MotivationType.FINANCIAL)
        >>> attack = model.generate_insider_attack(profile)
        >>> print(attack.detection_probability)
    """

    def __init__(self) -> None:
        """Initialize the insider threat model."""
        pass

    def calculate_detection_probability(
        self,
        baseline_deviation: float,
        data_volume: float,
        time_anomaly: float = 0.0,
        dlp_trigger: bool = False
    ) -> float:
        """Calculate probability of detecting an insider threat.

        Formula:
        P_detect = baseline_deviation*0.3 + data_volume*0.3 + time_anomaly*0.2 + dlp_trigger*0.2

        Args:
            baseline_deviation: Deviation from normal behavior [0.0, 1.0]
            data_volume: Volume of data involved [0.0, 1.0]
            time_anomaly: Time-based anomaly score [0.0, 1.0]
            dlp_trigger: Whether DLP was triggered

        Returns:
            Detection probability [0.0, 1.0]
        """
        dlp_score = 0.2 if dlp_trigger else 0.0

        return (
            baseline_deviation * 0.3 +
            data_volume * 0.3 +
            time_anomaly * 0.2 +
            dlp_score
        )

    def calculate_attack_probability(
        self,
        profile: InsiderProfile,
        context: Optional[Dict[str, Any]] = None
    ) -> float:
        """Calculate probability of insider attack based on profile and context.

        Args:
            profile: Insider profile
            context: Optional context (e.g., recent_layoffs, project_failure)

        Returns:
            Attack probability [0.0, 1.0]
        """
        context = context or {}

        # Base probability from motivation
        base_prob = 0.1

        # Adjust based on motivation type
        if profile.motivation_type == MotivationType.FINANCIAL:
            base_prob += profile.financial_pressure * 0.4
        elif profile.motivation_type == MotivationType.REVENGE:
            base_prob += profile.grievance_level * 0.5
        elif profile.motivation_type == MotivationType.IDEOLOGY:
            base_prob += 0.3
        elif profile.motivation_type == MotivationType.COERCION:
            base_prob += 0.4

        # Context modifiers
        if context.get("recent_layoffs", False):
            base_prob += 0.15
        if context.get("project_failure", False):
            base_prob += 0.1
        if context.get("promotion_denied", False):
            base_prob += 0.1

        return min(1.0, base_prob)

    def simulate_data_exfiltration(
        self,
        profile: InsiderProfile,
        data_volume: float,
        context: Optional[Dict[str, Any]] = None
    ) -> InsiderAttack:
        """Simulate a data exfiltration attack.

        Args:
            profile: Insider profile
            data_volume: Volume of data to exfiltrate [0.0, 1.0]
            context: Optional context

        Returns:
            InsiderAttack result
        """
        context = context or {}

        # Calculate detection probability
        baseline_deviation = context.get("baseline_deviation", data_volume * 0.5)
        time_anomaly = context.get("time_anomaly", 0.0)
        dlp_trigger = context.get("dlp_trigger", False)

        detection_prob = self.calculate_detection_probability(
            baseline_deviation, data_volume, time_anomaly, dlp_trigger
        )

        # Determine if detected
        detected = random.random() < detection_prob

        return InsiderAttack(
            attack_type="data_exfiltration",
            motivation=profile.motivation_type,
            data_volume=data_volume,
            detected=detected,
            detection_probability=detection_prob
        )

    def simulate_privilege_abuse(
        self,
        profile: InsiderProfile,
        context: Optional[Dict[str, Any]] = None
    ) -> InsiderAttack:
        """Simulate a privilege abuse attack.

        Args:
            profile: Insider profile (must have privileged=True)
            context: Optional context

        Returns:
            InsiderAttack result
        """
        context = context or {}

        if not profile.privileged:
            # Non-privileged users can't abuse privileges
            return InsiderAttack(
                attack_type="privilege_abuse",
                motivation=profile.motivation_type,
                data_volume=0.0,
                detected=False,
                detection_probability=0.0
            )

        # Calculate detection probability
        baseline_deviation = context.get("baseline_deviation", 0.6)
        data_volume = context.get("data_volume", 0.3)
        time_anomaly = context.get("time_anomaly", 0.3)
        dlp_trigger = context.get("dlp_trigger", False)

        detection_prob = self.calculate_detection_probability(
            baseline_deviation, data_volume, time_anomaly, dlp_trigger
        )

        # Determine if detected
        detected = random.random() < detection_prob

        return InsiderAttack(
            attack_type="privilege_abuse",
            motivation=profile.motivation_type,
            data_volume=data_volume,
            detected=detected,
            detection_probability=detection_prob
        )

    def generate_insider_attack(
        self,
        profile: InsiderProfile,
        context: Optional[Dict[str, Any]] = None
    ) -> InsiderAttack:
        """Generate an insider attack based on profile.

        Randomly chooses between data exfiltration and privilege abuse.

        Args:
            profile: Insider profile
            context: Optional context

        Returns:
            InsiderAttack result
        """
        context = context or {}

        # Randomly choose attack type
        if random.random() < 0.5:
            data_volume = context.get("data_volume", random.uniform(0.3, 0.8))
            return self.simulate_data_exfiltration(profile, data_volume, context)
        else:
            return self.simulate_privilege_abuse(profile, context)

    def calculate_insider_metrics(
        self,
        n_trials: int,
        profile: InsiderProfile,
        context: Optional[Dict[str, Any]] = None
    ) -> InsiderMetrics:
        """Calculate insider threat metrics over multiple trials.

        Args:
            n_trials: Number of simulation trials
            profile: Insider profile
            context: Optional context

        Returns:
            InsiderMetrics with aggregated results
        """
        context = context or {}

        detected_count = 0
        total_damage = 0.0

        for _ in range(n_trials):
            attack = self.generate_insider_attack(profile, context)
            if attack.detected:
                detected_count += 1
            total_damage += attack.data_volume

        success_rate = 1.0 - (detected_count / n_trials) if n_trials > 0 else 0.0
        detection_rate = detected_count / n_trials if n_trials > 0 else 0.0
        avg_damage = total_damage / n_trials if n_trials > 0 else 0.0

        return InsiderMetrics(
            success_rate=success_rate,
            detection_rate=detection_rate,
            avg_damage=avg_damage
        )

    def compare_insider_vs_external(
        self,
        insider_profile: InsiderProfile,
        external_success_rate: float = 0.3,
        external_detection_rate: float = 0.7
    ) -> Dict[str, Any]:
        """Compare insider vs external attacker metrics.

        Args:
            insider_profile: Insider profile
            external_success_rate: Known external success rate
            external_detection_rate: Known external detection rate

        Returns:
            Dictionary with comparison metrics
        """
        insider_metrics = self.calculate_insider_metrics(100, insider_profile)

        return {
            "insider_success_rate": insider_metrics.success_rate,
            "insider_detection_rate": insider_metrics.detection_rate,
            "external_success_rate": external_success_rate,
            "external_detection_rate": external_detection_rate,
            "insider_higher_success": insider_metrics.success_rate > external_success_rate,
            "insider_lower_detection": insider_metrics.detection_rate < external_detection_rate
        }
