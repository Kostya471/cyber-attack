## ADDED Requirements

### Requirement: Apply node configuration to simulation
The system SHALL allow users to apply dashboard node configuration to attack simulations. When applied, the configuration SHALL affect all subsequent simulation runs and update all charts and statistics accordingly.

#### Scenario: Apply node configuration before simulation
- **WHEN** user configures nodes in dashboard and clicks "Apply to Simulation"
- **THEN** the node configuration is stored as the active simulation configuration
- **AND** subsequent attack simulations use the applied configuration
- **AND** all charts and statistics reflect the applied node configuration

#### Scenario: Re-apply modified configuration
- **WHEN** user modifies node configuration after initial application
- **AND** clicks "Apply to Simulation" again
- **THEN** the simulation uses the updated configuration
- **AND** all charts and statistics update to reflect new configuration

#### Scenario: Configuration affects simulation results
- **WHEN** node configuration is applied to simulation
- **THEN** simulation attack results, charts, and statistics SHALL reflect the configured node properties
- **AND** different node configurations SHALL produce different simulation outcomes
