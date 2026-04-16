## ADDED Requirements

### Requirement: Dashboard loads within 3 seconds
The dashboard SHALL load on localhost:8050 and display all components within 3 seconds of request.

#### Scenario: Initial page load
- **WHEN** user navigates to http://localhost:8050
- **THEN** dashboard page renders with all sections visible within 3 seconds

#### Scenario: Page refresh
- **WHEN** user refreshes the browser
- **THEN** dashboard reloads within 3 seconds

### Requirement: Control panel allows configuration changes
The control panel SHALL allow users to modify simulation parameters including network config, attacker profile, number of runs, random seed, human factor toggle, and RL agent toggle.

#### Scenario: Network config selection
- **WHEN** user selects a network configuration from dropdown
- **THEN** selected network is used for next simulation run

#### Scenario: Attacker profile selection
- **WHEN** user selects attacker profile (novice/expert/apt/insider)
- **THEN** selected profile defines attacker behavior for simulation

#### Scenario: Number of runs adjustment
- **WHEN** user adjusts runs slider (10-1000)
- **THEN** simulation executes exactly the specified number of runs

#### Scenario: Random seed input
- **WHEN** user enters a seed value
- **THEN** simulation produces reproducible results when re-run with same seed

#### Scenario: Human factor toggle
- **WHEN** user enables/disables human factor toggle
- **THEN** simulation includes or excludes human behavior modeling

#### Scenario: RL agent toggle
- **WHEN** user enables/disables RL agent toggle
- **THEN** simulation uses RL agent or adaptive planner accordingly

### Requirement: Network graph displays all nodes with correct zones
The network visualization SHALL display all 24 nodes with correct zone coloring (USER_SEGMENT, SERVER_SEGMENT, DMZ) and support interactive zoom/pan.

#### Scenario: Network graph renders
- **WHEN** dashboard loads with default network
- **THEN** all 24 nodes display with correct zone colors

#### Scenario: Zoom interaction
- **WHEN** user scrolls mouse wheel over graph
- **THEN** graph zooms in/out smoothly

#### Scenario: Pan interaction
- **WHEN** user drags on graph
- **THEN** graph pans in the drag direction

### Requirement: Metrics panel displays all required metrics
The metrics panel SHALL display MTTC with 95% CI, Attack Success Rate, Detection Rate, Risk Score (0-10 gauge), and Critical Asset Exposure.

#### Scenario: MTTC display
- **WHEN** simulation completes
- **THEN** MTTC value displays with 95% confidence interval

#### Scenario: Attack Success Rate display
- **WHEN** simulation completes
- **THEN** Attack Success Rate percentage displays

#### Scenario: Detection Rate display
- **WHEN** simulation completes
- **THEN** Detection Rate percentage displays

#### Scenario: Risk Score gauge
- **WHEN** simulation completes
- **THEN** Risk Score displays as gauge from 0-10

#### Scenario: Critical Asset Exposure display
- **WHEN** simulation completes
- **THEN** Critical Asset Exposure count displays

### Requirement: Run Simulation button executes simulation
The control panel SHALL include a Run Simulation button that executes the configured simulation and updates all visualizations.

#### Scenario: Simulation execution
- **WHEN** user clicks "Run Simulation" button
- **THEN** simulation executes with configured parameters and results display

#### Scenario: Export Results button
- **WHEN** user clicks "Export Results" button
- **THEN** results export in selected format (PDF, JSON, CSV)