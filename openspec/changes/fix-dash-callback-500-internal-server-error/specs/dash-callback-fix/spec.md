## ADDED Requirements

### Requirement: Run Simulation callback shall handle exceptions gracefully
The run_simulation callback in src/visualization/dash_app.py SHALL catch all exceptions and return user-friendly error messages instead of propagating exceptions that cause HTTP 500 errors.

#### Scenario: Exception during simulation
- **WHEN** user clicks "Run Simulation" and an exception occurs during execution
- **THEN** callback SHALL catch the exception, log the full traceback to terminal, and return error message to user without returning HTTP 500

### Requirement: Run Simulation callback shall return exactly 12 values
The callback SHALL return exactly 12 values matching all Output declarations in the @app.callback decorator.

#### Scenario: Successful simulation returns 12 values
- **WHEN** simulation completes successfully
- **THEN** callback SHALL return values for all 12 outputs: mttc-value, mttc-ci, asr-value, detection-rate-value, cae-value, risk-score-gauge, attack-flow-sankey, detection-layer-sankey, simulation-store, metrics-store, simulation-progress, run-simulation-button

#### Scenario: Error returns error message with no_update for others
- **WHEN** an error occurs during simulation
- **THEN** callback SHALL return error message for the first output and dash.no_update for the remaining 11 outputs

### Requirement: RL agent shall fall back gracefully when model is unavailable
When RL agent checkbox is enabled but the RL model file is missing or fails to load, the callback SHALL disable RL and fall back to adaptive planner without crashing.

#### Scenario: RL model file not found
- **WHEN** user enables RL agent checkbox and clicks Run Simulation, but models/rl_attacker_v1.0.zip does not exist
- **THEN** callback SHALL log a warning, disable RL, and continue simulation with adaptive planner

#### Scenario: RL model loading throws exception
- **WHEN** user enables RL agent checkbox and clicks Run Simulation, but AttackerAgent.load() throws an exception
- **THEN** callback SHALL log the error, disable RL, and fall back to adaptive planner

### Requirement: Callback shall include debug logging
The callback SHALL print debug information to terminal for troubleshooting.

#### Scenario: Debug logging on callback entry
- **WHEN** callback is triggered
- **THEN** callback SHALL print input parameter values (n_clicks, network, attacker, runs, seed, human_factor, rl_enabled) to terminal

#### Scenario: Debug logging on error
- **WHEN** an exception occurs during simulation
- **THEN** callback SHALL print "=== CALLBACK ERROR ===" followed by the full traceback

### Requirement: User shall receive friendly error messages
When an error occurs, the user SHALL see a truncated error message (max 100 characters) in the UI instead of a generic HTTP 500 error.

#### Scenario: Error message displayed to user
- **WHEN** an exception occurs during simulation
- **THEN** the first output (mttc-value) SHALL display "Error: {exception message truncated to 100 chars}"
