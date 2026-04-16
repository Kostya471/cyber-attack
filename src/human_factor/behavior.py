"""Human behavior simulator for time-based and context-based state modifications.

This module provides the HumanBehaviorSimulator class that models human cognitive
states based on time of day, day of week, and contextual factors.

Time-based modifiers:
- 9-11 AM: alertness *= 1.2
- 2-4 PM: alertness *= 0.8, fatigue += 0.2
- 17+: compliance *= 0.7, stress += 0.1

Day-based modifiers:
- Monday (0): stress += 0.15, alertness *= 0.9
- Friday (4): alertness *= 0.85, compliance *= 0.8

Context-based modifiers:
- recent_incident: alertness *= 1.3
- deadline_pressure: stress += 0.2, compliance *= 0.6
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, Optional


@dataclass
class HumanState:
    """Represents the current cognitive state of a human user.

    Attributes:
        alertness: Level of alertness/attention [0.0, 1.0]
        fatigue: Level of fatigue [0.0, 1.0]
        stress: Level of stress [0.0, 1.0]
        compliance: Tendency to follow procedures [0.0, 1.0]
    """

    alertness: float = 0.5
    fatigue: float = 0.5
    stress: float = 0.5
    compliance: float = 0.5

    def clamp(self) -> HumanState:
        """Clamp all values to [0.0, 1.0] range.

        Returns:
            New HumanState with clamped values
        """
        return HumanState(
            alertness=max(0.0, min(1.0, self.alertness)),
            fatigue=max(0.0, min(1.0, self.fatigue)),
            stress=max(0.0, min(1.0, self.stress)),
            compliance=max(0.0, min(1.0, self.compliance))
        )


class HumanBehaviorSimulator:
    """Simulates human cognitive behavior based on time and context.

    Applies various modifiers to base cognitive state based on:
    - Time of day (hour)
    - Day of week
    - Contextual factors (recent incidents, deadline pressure)

    Example:
        >>> simulator = HumanBehaviorSimulator()
        >>> state = simulator.update_state(context={"deadline_pressure": True})
        >>> print(state.alertness)
        0.5
    """

    def __init__(self, base_state: Optional[HumanState] = None) -> None:
        """Initialize the simulator with optional base state.

        Args:
            base_state: Initial human state (defaults to balanced state)
        """
        self.base_state = base_state or HumanState()

    def update_state(
        self,
        context: Optional[Dict[str, Any]] = None,
        current_time: Optional[datetime] = None
    ) -> HumanState:
        """Update human state based on time and context.

        Applies modifiers in order:
        1. Base state initialization
        2. Time-of-day modifiers
        3. Day-of-week modifiers
        4. Context modifiers

        Args:
            context: Context dictionary with optional keys:
                - recent_incident: bool
                - deadline_pressure: bool
            current_time: Time to use for calculations (defaults to now)

        Returns:
            Updated HumanState with all modifiers applied
        """
        context = context or {}
        current_time = current_time or datetime.now()

        # Start with base state
        state = HumanState(
            alertness=self.base_state.alertness,
            fatigue=self.base_state.fatigue,
            stress=self.base_state.stress,
            compliance=self.base_state.compliance
        )

        # Apply time-of-day modifiers
        state = self._apply_time_modifiers(state, current_time)

        # Apply day-of-week modifiers
        state = self._apply_day_modifiers(state, current_time)

        # Apply context modifiers
        state = self._apply_context_modifiers(state, context)

        # Clamp all values to [0.0, 1.0]
        return state.clamp()

    def _apply_time_modifiers(
        self,
        state: HumanState,
        current_time: datetime
    ) -> HumanState:
        """Apply time-of-day based modifiers.

        Args:
            state: Current human state
            current_time: Current datetime

        Returns:
            Modified HumanState
        """
        hour = current_time.hour

        # Morning alertness boost (9-11 AM)
        if 9 <= hour <= 11:
            state.alertness *= 1.2

        # Afternoon fatigue (2-4 PM)
        if 14 <= hour <= 16:
            state.alertness *= 0.8
            state.fatigue += 0.2

        # End of day compliance drop (17+)
        if hour >= 17:
            state.compliance *= 0.7
            state.stress += 0.1

        return state

    def _apply_day_modifiers(
        self,
        state: HumanState,
        current_time: datetime
    ) -> HumanState:
        """Apply day-of-week based modifiers.

        Monday = 0, Friday = 4 (from weekday() method)

        Args:
            state: Current human state
            current_time: Current datetime

        Returns:
            Modified HumanState
        """
        day_of_week = current_time.weekday()

        # Monday stress increase
        if day_of_week == 0:
            state.stress += 0.15
            state.alertness *= 0.9

        # Friday alertness reduction
        if day_of_week == 4:
            state.alertness *= 0.85
            state.compliance *= 0.8

        return state

    def _apply_context_modifiers(
        self,
        state: HumanState,
        context: Dict[str, Any]
    ) -> HumanState:
        """Apply context-based modifiers.

        Args:
            state: Current human state
            context: Context dictionary

        Returns:
            Modified HumanState
        """
        # Recent incident alert
        if context.get("recent_incident", False):
            state.alertness *= 1.3

        # Deadline pressure
        if context.get("deadline_pressure", False):
            state.stress += 0.2
            state.compliance *= 0.6

        return state

    def get_state_at_hour(
        self,
        hour: int,
        day_of_week: int = 0,
        context: Optional[Dict[str, Any]] = None
    ) -> HumanState:
        """Get human state at a specific hour and day.

        Convenience method for testing and simulation.

        Args:
            hour: Hour of day (0-23)
            day_of_week: Day of week (0=Monday, 6=Sunday)
            context: Optional context dictionary

        Returns:
            HumanState at the specified time
        """
        # Create a datetime with the specified hour and day
        # Use a fixed date (Monday)
        base_date = datetime(2024, 1, 1)  # Monday
        target_time = base_date.replace(hour=hour)

        # Adjust for day of week
        days_ahead = day_of_week - target_time.weekday()
        if days_ahead <= 0:
            days_ahead += 7
        target_time = target_time.replace(day=base_date.day + days_ahead)

        return self.update_state(context, target_time)
