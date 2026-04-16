## ADDED Requirements

### Requirement: Monte Carlo Simulation Engine
The system SHALL provide a `MonteCarloEngine` that runs attack simulations using stochastic sampling. The engine MUST support a configurable number of iterations (default 100) and a seed for reproducibility. Execution time for 100 runs shall be under 10 seconds on typical hardware.

#### Scenario: Reproducible Run
- **WHEN** the engine is executed with a fixed seed
- **THEN** the sequence of simulation results shall be identical across runs.

#### Scenario: Performance Constraint
- **WHEN** the engine runs 100 simulations on a 24‑node network
- **THEN** total execution time shall be less than 10 seconds.
