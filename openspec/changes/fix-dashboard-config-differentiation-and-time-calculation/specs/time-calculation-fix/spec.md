## ADDED Requirements

### Requirement: get_total_duration returns simulated time
The `get_total_duration()` method in `attack_state.py` SHALL return the simulated attack duration calculated as `len(self.history) × STEP_TIME` instead of wall-clock time.

#### Scenario: Duration equals steps multiplied by STEP_TIME
- **WHEN** simulation completes with 25 steps
- **THEN** `get_total_duration()` returns 25 seconds (25 × 1.0 STEP_TIME)

#### Scenario: Duration shows meaningful range
- **WHEN** simulation runs to completion
- **THEN** displayed duration is in range 15-50 seconds (not 0.01-0.02 seconds)

### Requirement: STEP_TIME constant defined in engine
The STEP_TIME constant SHALL be defined in `engine.py` with value 1.0 second per simulation step.

#### Scenario: STEP_TIME is accessible
- **WHEN** other modules need STEP_TIME value
- **THEN** they can import it from engine module

### Requirement: Dashboard displays correct simulated duration
The dashboard metrics SHALL display the simulated duration in seconds, not the actual Python execution time.

#### Scenario: Dashboard shows simulated time
- **WHEN** simulation completes and dashboard updates
- **THEN** MTTC metric displays values in 15-50 second range