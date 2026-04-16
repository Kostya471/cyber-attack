## ADDED Requirements

### Requirement: Single callback handles button children output
The dashboard callback system SHALL ensure that only one callback function updates the `run-simulation-button.children` output to prevent duplicate output errors in Dash.

#### Scenario: Button state updates correctly
- **WHEN** user clicks "Run Simulation" button
- **THEN** the button displays "Running..." state without duplicate callback errors

#### Scenario: Reset restores button state
- **WHEN** user clicks "Reset" button
- **THEN** the button displays "Run Simulation" state without duplicate callback errors

#### Scenario: No callback conflict in browser console
- **WHEN** dashboard is loaded and buttons are clicked
- **THEN** browser console shows no "Output is already in use" errors
