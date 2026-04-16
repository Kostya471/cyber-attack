## Why

The Dashboard starts successfully (HTTP 200), but clicking "Run Simulation" button returns HTTP 500 Internal Server Error. The error occurs in the callback function when trying to execute `POST http://127.0.0.1:8050/_dash-update-component`. This makes the dashboard non-functional for demonstrations until the callback executes without a 500 error.

## What Changes

- Add comprehensive try/except error handling to the `run_simulation` callback in `src/visualization/dash_app.py`
- Implement graceful fallback for RL agent when model file is missing or fails to load
- Add debug logging to the callback function for troubleshooting
- Ensure callback returns exactly 12 values matching all Output declarations
- Return user-friendly error messages instead of propagating exceptions (which cause 500 errors)

## Capabilities

### New Capabilities

- `dash-callback-fix`: Comprehensive error handling and graceful fallback for the run simulation callback in the Dash dashboard

### Modified Capabilities

- (none - this is a bug fix that doesn't change spec-level behavior)

## Impact

- **File Modified**: `src/visualization/dash_app.py` (callback function)
- **Related Files**: 
  - `src/ml/attacker_agent.py` (RL agent loading)
  - `src/simulator/engine.py` (simulation engine)
  - `models/rl_attacker_v1.0.zip` (RL model file)
  - `configs/network/techno_stroy_full.json` (default network config)
- **Framework**: Dash 4.x
- **Python Version**: 3.14.3
