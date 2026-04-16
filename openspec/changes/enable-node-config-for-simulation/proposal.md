## Why

Node configuration set by users in the dashboard cannot currently be applied to attack simulations. This limits the ability to test different node setups and see how changes affect attack outcomes, charts, and statistics.

## What Changes

- Add ability to apply dashboard node configuration to simulations
- Node config changes persist and affect subsequent simulation runs
- All simulation charts and statistics update based on applied node configuration
- Configuration can be modified and re-applied before running new simulations

## Capabilities

### New Capabilities
- `simulation-node-config`: Allows applying user-defined node configuration to attack simulations, affecting all subsequent simulation results, charts, and statistics

### Modified Capabilities
- `simulation`: Extend to read and apply node configuration from dashboard settings before running attack simulations

## Impact

- Dashboard node configuration system
- Simulation engine
- Attack visualization and statistics components
