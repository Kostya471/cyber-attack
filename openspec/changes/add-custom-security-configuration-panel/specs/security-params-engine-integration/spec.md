## ADDED Requirements

### Requirement: Engine Accepts Custom Security Parameters
The simulation engine SHALL accept custom security parameters via a `node_security_config` key in the context dictionary passed to `_calculate_exploitation_probability`.

#### Scenario: Engine uses custom detection probability
- **WHEN** context contains `node_security_config` with `detection_probability` for target node
- **THEN** engine SHALL use custom value instead of default

#### Scenario: Engine uses custom exploitation difficulty
- **WHEN** context contains `node_security_config` with `exploitation_difficulty` for target node
- **THEN** engine SHALL use custom value instead of default

#### Scenario: Engine uses custom security effectiveness
- **WHEN** context contains `node_security_config` with `security_effectiveness` for target node
- **THEN** engine SHALL use custom value instead of default

#### Scenario: Engine uses custom patch status
- **WHEN** context contains `node_security_config` with `patch_status` for target node
- **THEN** engine SHALL apply patch factor: not_patched=1.0, partial=0.5, patched=0.05

### Requirement: Fallback to Defaults
When custom parameters are not provided in context, the engine SHALL use existing hardcoded default values.

#### Scenario: Missing custom config uses defaults
- **WHEN** context does not contain `node_security_config` for target node
- **THEN** engine SHALL calculate exploitation probability using existing default logic

### Requirement: Per-Node Configuration
The engine SHALL support different security parameters for different nodes within the same simulation.

#### Scenario: Different nodes have different configs
- **WHEN** context contains different `node_security_config` values for nodes A and B
- **THEN** exploitation probability for attacks against A SHALL use A's config
- **AND** exploitation probability for attacks against B SHALL use B's config

### Requirement: Invalid Parameter Handling
The engine SHALL handle invalid or out-of-range custom parameters gracefully by falling back to defaults.

#### Scenario: Invalid detection probability uses default
- **WHEN** custom `detection_probability` is outside 0.0-1.0 range
- **THEN** engine SHALL use default value instead

#### Scenario: Unknown patch status uses default
- **WHEN** custom `patch_status` is not one of valid options
- **THEN** engine SHALL use default patch factor
