## ADDED Requirements

### Requirement: Environment validation
The system SHALL verify all required dependencies (dash, plotly, networkx, pandas) are installed and importable before other validation tests run.

#### Scenario: Dependencies installed via mirror
- **WHEN** pip install is executed with mirror (pypi.tuna.tsinghua.edu.cn)
- **THEN** all packages (dash, plotly, networkx, pandas) SHALL be installed without timeout errors

#### Scenario: Dependencies are importable
- **WHEN** `python -c "import dash; import plotly; import networkx; import pandas"` is executed
- **THEN** no ImportError SHALL be raised

### Requirement: CLI commands functional
The system SHALL provide functional CLI commands accessible via `python src/main.py <command> --help`.

#### Scenario: CLI help works for all commands
- **WHEN** user executes `python src/main.py --help`
- **THEN** system SHALL display list of available commands (run, dashboard, animate, demo, export, predict, report, train)

#### Scenario: Dashboard command help
- **WHEN** user executes `python src/main.py dashboard --help`
- **THEN** system SHALL display dashboard command usage including --port parameter

### Requirement: Dashboard starts without crashes
The system SHALL start the dashboard server on the specified port and serve the main page without application crashes.

#### Scenario: Dashboard server starts
- **WHEN** `python src/main.py dashboard --port 8050` is executed
- **THEN** server SHALL start without Python exceptions
- **AND** server SHALL be accessible at localhost:8050

#### Scenario: Dashboard main page loads
- **WHEN** user navigates to localhost:8050 in a browser
- **THEN** main page SHALL display with control panel, metrics panel, and network graph container

### Requirement: Simulation runs end-to-end
The system SHALL execute a complete simulation from configuration to results file without crashes.

#### Scenario: Full simulation execution
- **WHEN** `python src/main.py run --config configs/network/techno_stroy_full.json --attacker configs/attackers/apt.json --n-runs 1` is executed
- **THEN** simulation SHALL complete without Python exceptions
- **AND** results SHALL be saved to results/simulation_results.json

### Requirement: Animation generates viewable HTML
The system SHALL generate an attack animation HTML file from simulation results that can be opened in a browser.

#### Scenario: Animation file created
- **WHEN** `python src/main.py animate --input results/simulation_results.json --output docs/animation.html` is executed
- **THEN** animation HTML file SHALL be created at docs/animation.html
- **AND** file SHALL contain valid HTML with plotly.js content

#### Scenario: Animation renders attack path
- **WHEN** animation.html is opened in browser
- **THEN** attack path visualization SHALL render showing nodes and edges

### Requirement: Demo scenarios execute successfully
The system SHALL execute all four demo scenarios (phishing, apt, insider, ransomware) without crashes.

#### Scenario: Phishing demo runs
- **WHEN** `python src/main.py demo -s phishing_demo` is executed
- **THEN** demo SHALL complete with exit code 0

#### Scenario: APT demo runs
- **WHEN** `python src/main.py demo -s apt_demo` is executed
- **THEN** demo SHALL complete with exit code 0

#### Scenario: Insider demo runs
- **WHEN** `python src/main.py demo -s insider_demo` is executed
- **THEN** demo SHALL complete with exit code 0

#### Scenario: Ransomware demo runs
- **WHEN** `python src/main.py demo -s ransomware_demo` is executed
- **THEN** demo SHALL complete with exit code 0

### Requirement: Known issues documented
The system SHALL create and maintain a known_issues.md file documenting all unresolved problems categorized by severity.

#### Scenario: Known issues file exists
- **WHEN** validation stage is complete
- **THEN** docs/known_issues.md SHALL exist at project root

#### Scenario: Issues categorized by priority
- **WHEN** known_issues.md is created
- **THEN** issues SHALL be categorized as Category A (Critical), B (High), C (Medium), or D (Low)
- **AND** each issue SHALL include ID, description, file path, status, and notes
