## ADDED Requirements

### Requirement: Network topology resolution for scenario configs

When a scenario config is loaded without embedded `nodes` and `edges`, the system SHALL automatically resolve the network topology to use for simulation.

#### Scenario: Scenario with embedded network topology
- **WHEN** scenario config contains `"network": {"nodes": [...], "edges": [...]}`
- **THEN** system SHALL use the embedded topology directly

#### Scenario: Scenario with network reference
- **WHEN** scenario config contains `"network": "<path-to-network-config>"`
- **THEN** system SHALL load the referenced network config and use it

#### Scenario: Scenario with default network
- **WHEN** scenario config contains `"default_network": true`
- **THEN** system SHALL load `configs/network/techno_stroy_full.json` as the default topology

#### Scenario: Scenario without network topology
- **WHEN** scenario config contains neither `network` nor `default_network` flag
- **THEN** system SHALL raise `ConfigurationError` with message: "Scenario does not contain network topology and no default network specified"

### Requirement: Empty network validation

When `Network` model receives empty or missing `nodes`/`edges`, the system SHALL handle this gracefully.

#### Scenario: Empty nodes list