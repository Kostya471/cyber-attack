## ADDED Requirements

### Requirement: Phishing demo scenario exists
The system SHALL include a pre-configured phishing campaign demo scenario.

#### Scenario: Phishing demo loads
- **WHEN** demo scenario "phishing_demo" is selected
- **THEN** scenario loads with 100 employees, varied awareness levels

#### Scenario: Human factor demonstration
- **WHEN** phishing_demo runs with human factors enabled
- **THEN** click rates vary based on user awareness levels

### Requirement: APT demo scenario exists
The system SHALL include a pre-configured APT-style multi-stage attack demo scenario.

#### Scenario: APT demo loads
- **WHEN** demo scenario "apt_demo" is selected
- **THEN** scenario loads with multi-stage attack configuration

#### Scenario: RL agent optimization display
- **WHEN** apt_demo runs with RL agent
- **THEN** agent optimization decisions are visible in results

#### Scenario: RL vs rule-based comparison
- **WHEN** apt_demo runs
- **THEN** results compare RL agent vs rule-based planner performance

### Requirement: Insider demo scenario exists
The system SHALL include a pre-configured insider threat demo scenario.

#### Scenario: Insider demo loads
- **WHEN** demo scenario "insider_demo" is selected
- **THEN** scenario loads with insider threat configuration

#### Scenario: Privilege abuse detection
- **WHEN** insider_demo runs
- **THEN** privilege abuse attempts are tracked and displayed

#### Scenario: Insider vs external comparison
- **WHEN** insider_demo runs
- **THEN** success rates compare insider vs external attackers

### Requirement: Ransomware demo scenario exists
The system SHALL include a pre-configured ransomware attack demo scenario.

#### Scenario: Ransomware demo loads
- **WHEN** demo scenario "ransomware_demo" is selected
- **THEN** scenario loads with ransomware attack configuration

#### Scenario: Impact stage visualization
- **WHEN** ransomware_demo runs
- **THEN** impact stage progression is visualized

#### Scenario: MTTC metrics display
- **WHEN** ransomware_demo completes
- **THEN** MTTC metrics display for ransomware scenario

### Requirement: Demo scenarios are executable via CLI
The demo scenarios SHALL be executable through the CLI.

#### Scenario: CLI demo command
- **WHEN** user runs `python src/main.py demo --scenario phishing_demo`
- **THEN** phishing demo scenario executes and displays results