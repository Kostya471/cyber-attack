## ADDED Requirements

### Requirement: Simulation duration SHALL be calculated based on step count
The system SHALL calculate `get_total_duration()` by multiplying the number of simulation steps in `history` by `STEP_TIME`, producing simulated time in the 15-50 second range instead of wall-clock time.

#### Scenario: Duration returns simulated time for short attack
- **WHEN** `get_total_duration()` is called after 100 simulation steps with `STEP_TIME=0.15`
- **THEN** the result SHALL be 15.0 seconds

#### Scenario: Duration returns simulated time for long attack
- **WHEN** `get_total_duration()` is called after 333 simulation steps with `STEP_TIME=0.15`
- **THEN** the result SHALL be approximately 50 seconds

### Requirement: MTTC display SHALL reflect simulated time
The dashboard SHALL display MTTC values in the 15-50 second range, representing simulated attack duration, not wall-clock execution time.

#### Scenario: Dashboard shows realistic MTTC
- **WHEN** the simulation completes an attack scenario
- **THEN** the MTTC displayed SHALL be between 15-50 seconds
