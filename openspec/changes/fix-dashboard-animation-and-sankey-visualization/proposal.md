## Why

Dashboard visualization is broken and unusable for demonstrations. The animation does not play (all nodes show green/SAFE state) due to `update_animation()` returning a file path string instead of a Plotly Figure object. The Sankey diagram is unreadable ("spaghetti" visualization) because it shows all 250+ transitions from 100 simulation runs instead of the top 15 most frequent paths. This needs to be fixed now as dashboard visualization is key for project demonstrations.

## What Changes

- **Fix Dashboard Animation Playback**: Modify `update_animation()` callback in `dash_app.py` to return a `go.Figure` object with animation frames instead of a file path string
- **Fix Sankey Visualization Readability**: Modify `create_attack_flow_sankey()` in `graphs.py` to use `compromised_nodes` (7-12 unique nodes) instead of `attack_path` (50 entries with 80% duplicates), and limit to TOP-15 transitions by frequency
- **Add Animation Figure Creation Function**: Add `create_dashboard_animation_figure()` function to `dash_app.py` that creates a proper Plotly Figure with frames for progressive attack visualization

## Capabilities

### New Capabilities
- `dashboard-animation-fix`: Fix dashboard animation to properly display progressive attack compromise with animation frames
- `sankey-visualization-fix`: Fix Sankey diagram to show only TOP-15 most frequent attack transitions for readability

### Modified Capabilities
<!-- No existing specs require requirement changes - this is a bug fix affecting implementation only -->

## Impact

### Files to Modify
| File | Priority | Changes |
|------|----------|---------|
| `src/visualization/dash_app.py` | P0 | Add `create_dashboard_animation_figure()`, fix `update_animation()` callback to return Figure |
| `src/visualization/graphs.py` | P1 | Fix `create_attack_flow_sankey()` to use `compromised_nodes`, limit to TOP-15 transitions |
| `src/visualization/animator.py` | P1 | May need method to return Figure (not file path) for dashboard integration |

### Root Causes
1. **Animation Bug**: `update_animation()` returns file path string instead of `go.Figure`, causing `Plotly.animate rejected` errors
2. **Sankey Bug**: Uses `attack_path` (50 entries with 80% duplicates) instead of `compromised_nodes` (7-12 unique), showing 250+ transitions instead of 15

### Data Sources
- `simulation_results.json`: `attack_path` has ~50 entries per run, `compromised_nodes` has 7-12 unique entries
