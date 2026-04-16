## ADDED Requirements

### Requirement: Dashboard CLI command
The main.py SHALL include a dashboard command to launch the web interface.

#### Scenario: Dashboard command execution
- **WHEN** user runs `python src/main.py dashboard --port 8050`
- **THEN** Dash server starts on specified port

#### Scenario: Default port
- **WHEN** user runs `python src/main.py dashboard` without port
- **THEN** server starts on default port 8050

### Requirement: Animate CLI command
The main.py SHALL include an animate command to generate attack animations.

#### Scenario: Animation generation
- **WHEN** user runs `python src/main.py animate --input results/simulation.json --output docs/animation.html`
- **THEN** animation HTML file is generated at specified output path

#### Scenario: Default output
- **WHEN** user runs animate command without output path
- **THEN** animation saves to default location

### Requirement: Demo CLI command
The main.py SHALL include a demo command to run pre-configured scenarios.

#### Scenario: Demo scenario execution
- **WHEN** user runs `python src/main.py demo --scenario phishing_demo`
- **THEN** phishing demo scenario executes and displays results

#### Scenario: Available scenarios list
- **WHEN** user runs `python src/main.py demo --list`
- **THEN** available demo scenarios are listed

### Requirement: Export CLI command
The main.py SHALL include an export command to save results in various formats.

#### Scenario: PDF export
- **WHEN** user runs `python src/main.py export --format pdf --output docs/report.pdf`
- **THEN** PDF report is generated at specified path

#### Scenario: JSON export
- **WHEN** user runs `python src/main.py export --format json --output results.json`
- **THEN** JSON results file is generated

#### Scenario: CSV export
- **WHEN** user runs `python src/main.py export --format csv --output results.csv`
- **THEN** CSV results file is generated

### Requirement: CLI help displays all commands
The CLI SHALL provide help documentation for all commands.

#### Scenario: Main help
- **WHEN** user runs `python src/main.py --help`
- **THEN** all available commands are listed

#### Scenario: Command-specific help
- **WHEN** user runs `python src/main.py dashboard --help`
- **THEN** dashboard command options are displayed