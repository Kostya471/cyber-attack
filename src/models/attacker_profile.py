"""Attacker profile model used by the simulation engine.

Defines the skill level, resources, and preferred attack vectors.
"""

from __future__ import annotations

from enum import Enum
from typing import List

from pydantic import BaseModel, Field, field_validator, ConfigDict


class SkillLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class AttackerProfile(BaseModel):
    """Attacker profile with skill level, resources, and target preferences."""

    model_config = ConfigDict(validate_assignment=True)

    skill: SkillLevel = Field(..., description="Attacker skill level")
    resources: List[str] = Field(default_factory=list, description="Available resources/tools")
    target_preferences: List[str] = Field(default_factory=list, description="Preferred target node hostnames")

    @field_validator("resources")
    @classmethod
    def non_empty(cls, v: List[str]) -> List[str]:
        """Validate that all resource entries are non-empty strings."""
        for item in v:
            if not item:
                raise ValueError("Resource entries must be non‑empty strings")
        return v

