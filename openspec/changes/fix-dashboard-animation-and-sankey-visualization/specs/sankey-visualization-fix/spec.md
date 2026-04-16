## ADDED Requirements

### Requirement: Sankey diagram shall use compromised_nodes data source

The `create_attack_flow_sankey()` function in `graphs.py` SHALL use `result.get("compromised_nodes", [])` instead of `result.get("attack_path", [])` to build the Sankey diagram.

#### Scenario: Sankey uses unique compromised nodes
- **WHEN** building Sankey diagram from simulation results
- **THEN** the system SHALL use the `compromised_nodes` field which contains 7-12 unique nodes per run

#### Scenario: Sankey does not use attack_path with duplicates
- **WHEN** building Sankey diagram
- **THEN** the system SHALL NOT use `attack_path` field which contains ~50 entries with 80% consecutive duplicates

### Requirement: Sankey diagram shall display TOP-15 most frequent transitions

The Sankey diagram SHALL aggregate transitions across all simulation runs and display only the top 15 most frequent attack path transitions.

#### Scenario: Sankey shows maximum 15 transitions
- **WHEN** creating Sankey diagram
- **THEN** the system SHALL limit displayed transitions to 15 or fewer

#### Scenario: Sankey transitions are sorted by frequency
- **WHEN** displaying Sankey transitions
- **THEN** transitions SHALL be sorted by frequency (most common first)

#### Scenario: Sankey is readable without overlapping flows
- **WHEN** viewing the Sankey diagram
- **THEN** the visualization SHALL show clear, non-overlapping flows that are easy to follow

#### Scenario: Sankey title indicates top transitions
- **WHEN** displaying Sankey diagram
- **THEN** the title SHALL indicate "Top N Attack Transitions" where N is the actual number displayed

### Requirement: Sankey diagram shall aggregate data across multiple simulation runs

The Sankey SHALL aggregate transition data from all simulation runs to identify common attack patterns.

#### Scenario: Transitions counted across all runs
- **WHEN** building transition counts
- **THEN** each transition (node A → node B) SHALL be counted across all simulation results

#### Scenario: Single transition from multiple runs aggregated
- **WHEN** node A → node B transition occurs in 10 different runs
- **THEN** the Sankey link value SHALL be 10 representing the frequency
