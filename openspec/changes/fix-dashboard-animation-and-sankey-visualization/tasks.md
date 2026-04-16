## 1. Dashboard Animation Fix

- [x] 1.1 Read current `update_animation()` callback in `src/visualization/dash_app.py`
- [x] 1.2 Add `create_dashboard_animation_figure()` function to `dash_app.py` that:
  - Extracts attack path from first successful simulation run
  - Deduplicates consecutive nodes in attack path
  - Limits frames to max_frames=15
  - Creates Plotly Figure with animation frames
  - Returns `go.Figure` object (not file path)
- [x] 1.3 Update `update_animation()` callback to use new `create_dashboard_animation_figure()` function
- [x] 1.4 Return `dcc.Graph(figure=fig, ...)` instead of file path string

## 2. Sankey Visualization Fix

- [x] 2.1 Read current `create_attack_flow_sankey()` function in `src/visualization/graphs.py`
- [x] 2.2 Change data source from `attack_path` to `compromised_nodes`
- [x] 2.3 Add transition aggregation logic to count frequency across all simulation runs
- [x] 2.4 Sort transitions by frequency (descending)
- [x] 2.5 Limit to TOP-15 most frequent transitions
- [x] 2.6 Update Sankey title to indicate "Top N Attack Transitions"

## 3. Testing

- [x] 3.1 Test dashboard animation plays without Plotly.animate errors
- [x] 3.2 Verify animation shows progressive node compromise (green → red)
- [x] 3.3 Verify Sankey shows ≤15 transitions
- [x] 3.4 Verify Sankey is readable (no spaghetti/overlapping flows)
- [x] 3.5 Run full dashboard and verify both fixes work together
