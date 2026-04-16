"""Beta distribution utility for probabilistic modeling.

Implements a thin wrapper around the standard library's `random.betavariate`
function, providing a convenient `sample` method.
"""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class BetaDistribution:
    alpha: float
    beta: float

    def __post_init__(self) -> None:
        if self.alpha <= 0 or self.beta <= 0:
            raise ValueError("Alpha and beta parameters must be > 0")

    def sample(self) -> float:
        """Return a single random sample from the Beta distribution."""
        return random.betavariate(self.alpha, self.beta)

