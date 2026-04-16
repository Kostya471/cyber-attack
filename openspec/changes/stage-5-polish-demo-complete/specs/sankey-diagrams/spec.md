## ADDED Requirements

### Requirement: SankeyGenerator creates attack flow diagram
The SankeyGenerator SHALL create an interactive Sankey diagram showing attack flow between MITRE ATT&CK stages.

#### Scenario: Attack flow creation
- **WHEN** SankeyGenerator.create_attack_flow_sankey() is called with simulation results
- **THEN** a Plotly Sankey figure is returned showing stage-to-stage flow

#### Scenario: Flow width proportional to frequency
- **WHEN** Sankey diagram renders
- **THEN** link width is proportional to attack frequency between stages

#### Scenario: Interactive hover
- **WHEN** user hovers over Sankey link
- **THEN** statistics (count, percentage) display in tooltip

### Requirement: SankeyGenerator creates detection layer diagram
The SankeyGenerator SHALL create a Sankey diagram showing which detection layers caught attacks.

#### Scenario: Detection layer breakdown
- **WHEN** SankeyGenerator.create_detection_layer_sankey() is called
- **THEN** diagram shows flow from attack to detection layers (endpoint, behavioral, network, SIEM, human)

#### Scenario: Detection layer statistics
- **WHEN** user hovers over detection layer
- **THEN** catch rate and count display

### Requirement: Sankey diagrams integrate with dashboard
The Sankey diagrams SHALL be displayable within the Dash dashboard.

#### Scenario: Dashboard integration
- **WHEN** simulation completes
- **THEN** Sankey diagrams appear in results section of dashboard

#### Scenario: Diagram interactivity
- **WHEN** user interacts with Sankey in dashboard
- **THEN** diagrams support zoom, pan, and hover operations