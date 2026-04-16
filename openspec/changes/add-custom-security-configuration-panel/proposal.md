## Why

Network security parameters are currently hardcoded in JSON configuration files. Users cannot modify detection probabilities, exploitation difficulty, or security control effectiveness without manual file editing. An interactive dashboard panel will allow real-time, per-node security configuration without requiring technical file access.

## What Changes

- Add new "Security Configuration" tab to the dashboard
- Implement per-node security parameter inputs (detection probability, exploitation difficulty, security effectiveness, patch status)
- Add node selector dropdown populated from current network configuration
- Implement save/load configuration functionality as JSON files
- Add export/import functionality for sharing configurations between sessions
- Integrate custom security parameters into simulation engine calculations

## Capabilities

### New Capabilities
- `security-config-panel`: Interactive dashboard tab for configuring per-node security parameters with real-time validation, save/load, and export/import functionality
- `security-params-engine-integration`: Simulation engine support for custom per-node security parameters in exploitation probability calculations

### Modified Capabilities
- (none - existing specs remain unchanged)

## Impact

- **Files Modified**: `src/visualization/dash_app.py`, `src/visualization/components.py`, `src/simulator/engine.py`
- **New Dependencies**: None
- **Configuration Storage**: `configs/security/` directory for saved configurations
- **User-Facing Changes**: New tab in dashboard UI, modified simulation behavior when custom parameters are provided
