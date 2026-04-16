## Context

Currently, node configuration defined by users in the dashboard cannot be applied to attack simulations. Users can configure nodes but have no way to use this configuration when running simulations. The simulation engine does not read or incorporate dashboard node settings.

## Goals / Non-Goals

**Goals:**
- Allow users to apply dashboard node configuration to simulations
- Ensure applied configuration affects all subsequent simulation runs
- Update charts and statistics to reflect node configuration changes
- Support reconfiguration before running new simulations

**Non-Goals:**
- Creating new node types or node management UI
- Modifying the simulation algorithm itself
- Real-time simulation updates while running

## Decisions

1. **Configuration State Management**: Store applied node config in simulation state/context
   - Configuration is captured when user clicks "Apply" in dashboard
   - State persists until explicitly changed or reset

2. **Configuration Injection Point**: Apply node config before simulation execution
   - Simulation service reads applied config from shared state
   - Passes config to simulation engine as input parameters

3. **Chart/Statistics Refresh**: Trigger re-render after simulation completes with new config
   - Visualization components subscribe to configuration changes
   - Re-fetch data and redraw charts when config changes

## Risks / Trade-offs

- [Config not persisted across sessions] → Store in backend or localStorage
- [Large config size] → Validate and limit configuration scope
