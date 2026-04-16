## Why

Dashboard starts successfully but buttons don't update graphs. Error in browser console shows `Output 11 (run-simulation-button.children) is already in use`. This prevents the dashboard from functioning for demonstrations until fixed.

## What Changes

- Fix duplicate callback outputs in `src/visualization/dash_app.py`
- Ensure single callback handles all button state updates for `run-simulation-button.children`
- Verify no regression in other dashboard functionality

## Capabilities

### New Capabilities
<!-- Bug fix - no new capabilities -->

### Modified Capabilities
- `dash-dashboard`: Fix existing callback conflict (no requirement change, implementation fix only)

## Impact

- **File Modified**: `src/visualization/dash_app.py`
- **Dependencies**: dash, plotly, flask
- **Affected Features**: Button interactions, simulation triggering, graph updates
