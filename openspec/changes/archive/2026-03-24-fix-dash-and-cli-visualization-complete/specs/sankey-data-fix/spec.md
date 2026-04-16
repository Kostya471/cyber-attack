## ADDED Requirements

### Requirement: Attack Flow Sankey extracts data from simulation results

The Attack Flow Sankey diagram SHALL extract attack_path data from simulation results and display attack progression flows through the network.

#### Scenario: Sankey shows attack path when data available
- **WHEN** simulation results contain attack_path data
- **THEN** the Sankey diagram SHALL display nodes representing compromised hosts
- **AND** SHALL show links representing attack transitions between hosts

#### Scenario: Sankey aggregates multiple attack paths
- **WHEN** simulation results contain multiple successful runs
- **THEN** the Sankey SHALL aggregate all attack paths
- **AND** link thickness SHALL reflect frequency of that transition

### Requirement: Sankey displays attack flow diagram

The Sankey diagram SHALL show the flow of the attack through the network, not a "No attack path data available" message.

#### Scenario: Sankey replaces placeholder message
- **WHEN** attack_path data is available
- **THEN** the visualization SHALL show the actual Sankey diagram
- **AND** SHALL NOT show "No attack path data available"

### Requirement: Sankey node labels are hostnames

The Sankey diagram node labels SHALL display hostnames from the network nodes, not internal IDs.

#### Scenario: Node labels are readable
- **WHEN** Sankey diagram is rendered
- **THEN** each node SHALL display its hostname label
- **AND** labels SHALL be clearly visible in the diagram
