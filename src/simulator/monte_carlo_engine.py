"""Monte Carlo simulation engine skeleton.

The engine runs a configurable number of iterations, invoking a user‑provided
callback that performs a single simulation step. Timing constraints are left
to the caller; this skeleton provides the basic loop and optional parallelism.
"""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, List


class MonteCarloEngine:
    def __init__(self, iterations: int = 100, seed: int | None = None, max_workers: int = 4):
        self.iterations = iterations
        self.seed = seed
        self.max_workers = max_workers
        if seed is not None:
            import random
            random.seed(seed)

    def run(self, step_fn: Callable[[], any]) -> List[any]:
        """Execute ``iterations`` simulation steps.

        ``step_fn`` is a zero‑argument callable returning the result of a single
        simulation run. Results are collected in a list preserving order.
        """
        results: List[any] = []
        start = time.time()
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = [executor.submit(step_fn) for _ in range(self.iterations)]
            for f in as_completed(futures):
                results.append(f.result())
        _ = time.time() - start
        return results

