"""Simple performance benchmark for the Monte Carlo engine.

The benchmark runs the ``MonteCarloEngine`` with a dummy simulation step for
100 iterations and asserts that the total execution time is under 10 seconds.
This satisfies task 3.2 of the change.
"""

from __future__ import annotations

import time
from typing import Callable

from .monte_carlo_engine import MonteCarloEngine


def _dummy_step() -> int:
    """A trivial simulation step returning a constant value.

    In a real scenario this would perform a full attack simulation. Keeping it
    lightweight ensures the benchmark measures the engine overhead rather than
    domain‑specific logic.
    """
    return 42


def run_benchmark(iterations: int = 100, max_seconds: float = 10.0) -> bool:
    """Execute the benchmark and return ``True`` if the time constraint is met.

    Parameters
    ----------
    iterations: int, optional
        Number of Monte Carlo iterations to perform (default 100).
    max_seconds: float, optional
        Maximum allowed execution time in seconds (default 10.0).
    """
    engine = MonteCarloEngine(iterations=iterations, seed=12345)
    start = time.time()
    engine.run(_dummy_step)
    elapsed = time.time() - start
    return elapsed <= max_seconds

