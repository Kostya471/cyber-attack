## Context

Dashboard fails to update graphs because multiple `@app.callback` decorators in [`src/visualization/dash_app.py`](src/visualization/dash_app.py) are targeting the same output: `Output('run-simulation-button', 'children')`. Dash 4.x blocks duplicate outputs by default with error:

```
Output 11 (run-simulation-button.children) is already in use.
```

## Goals / Non-Goals

**Goals:**
- Eliminate duplicate callback output error
- Ensure single callback handles button state changes
- Restore full dashboard functionality

**Non-Goals:**
- No new features or capabilities
- No changes to component IDs or layout
- No modifications to simulation logic

## Decisions

### Decision: Combine Duplicate Callbacks

**Chosen Approach:** Merge all callbacks that update `run-simulation-button.children` into a single callback using multiple Inputs.

**Alternative 1 - `allow_duplicate=True`:** Quick fix but masks the problem rather than solving it properly.

**Alternative 2 - Remove duplicate output:** Risky if the output is actually needed by one callback.

**Rationale:** Combining callbacks into one is the proper fix that follows Dash best practices and ensures predictable behavior.

### Implementation Pattern

```python
@app.callback(
    Output('run-simulation-button', 'children'),
    [Input('run-button', 'n_clicks'),
     Input('reset-button', 'n_clicks'),
     Input('stop-button', 'n_clicks')],  # All button triggers
    prevent_initial_call=True
)
def handle_all_buttons(run_clicks, reset_clicks, stop_clicks):
    ctx = dash.callback_context
    if not ctx.triggered:
        return dash.no_update
    
    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if trigger_id == 'run-button':
        return "Running..."
    elif trigger_id == 'reset-button':
        return "Reset Dashboard"
    elif trigger_id == 'stop-button':
        return "Stop Simulation"
    
    return dash.no_update
```

## Risks / Trade-offs

[Low Risk] **Rollback:** Trivial - simply revert to original callback structure if issues arise.

[Low Risk] **Testing:** Manual testing via browser sufficient; no unit test changes needed.
