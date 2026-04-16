## Context

Dashboard visualization in `src/visualization/` has two critical bugs:

1. **Animation Bug**: The `update_animation()` callback in `dash_app.py` returns a file path string instead of a Plotly `go.Figure` object. This causes Plotly.js to reject the animation with `Plotly.animate rejected` error. All nodes display as green (SAFE state) regardless of simulation results.

2. **Sankey Bug**: The `create_attack_flow_sankey()` in `graphs.py` uses `attack_path` field which contains ~50 entries per run with 80% duplicates. This creates an unreadable "spaghetti" diagram with 250+ overlapping transitions. Should use `compromised_nodes` which contains only 7-12 unique compromised nodes per run.

**Affected Files:**
- `src/visualization/dash_app.py` - P0 priority (animation callback)
- `src/visualization/graphs.py` - P1 priority (Sankey data source)
- `src/visualization/animator.py` - P1 priority (may need Figure return method)

## Goals / Non-Goals

**Goals:**
- Fix dashboard animation to properly display progressive attack compromise
- Return `go.Figure` object with animation frames (not file path string)
- Fix Sankey to show only TOP-15 most frequent attack transitions
- Use `compromised_nodes` (unique) instead of `attack_path` (duplicates)

**Non-Goals:**
- Not creating new visualization features
- Not changing the animation for CLI or standalone HTML output
- Not modifying simulation engine data generation

## Decisions

### Decision 1: New `create_dashboard_animation_figure()` function

**Choice**: Create a dedicated function `create_dashboard_animation_figure()` in `dash_app.py` that returns a `go.Figure` with animation frames.

**Rationale**: 
- Separates dashboard-specific animation logic from the general animator module
- Dashboard has different requirements (callback returning Figure, not file)
- Direct integration without file I/O overhead

**Alternative**: Modify existing `animator.py` to return Figure directly.
- Rejected: Would affect CLI and other consumers unnecessarily
- Better to have dashboard-specific function

### Decision 2: Sankey TOP-15 frequency-based aggregation

**Choice**: Aggregate all transitions across simulation runs, count frequency, show only top 15.

**Rationale**: 
- `compromised_nodes` contains unique nodes in attack order (7-12 per run)
- Aggregating across all runs reveals most common attack paths
- TOP-15 limit ensures readable visualization

**Alternative**: Show only one simulation run's path.
- Rejected: Doesn't show overall attack patterns across multiple runs

### Decision 3: Use `compromised_nodes` not `attack_path`

**Choice**: Use `result.get("compromised_nodes", [])` for Sankey data source.

**Rationale**:
- `attack_path` has 50 entries with 80% consecutive duplicates (gateway → same node repeatedly)
- `compromised_nodes` has only unique nodes that were actually compromised
- Better representation of actual attack progression

## Risks / Trade-offs

[Risk] Animation frames may exceed browser performance with large networks
→ **Mitigation**: Limit to max_frames=15, use frame_step to sample attack path

[Risk] Sankey aggregation may lose temporal attack order
→ **Mitigation**: Only aggregate transitions (edges), not node states. Show direction clearly.

[Risk] Dash callback returning Figure object may have serialization issues
→ **Mitigation**: Test thoroughly; ensure Figure is properly constructed before returning

## Migration Plan

1. **Phase 1**: Add `create_dashboard_animation_figure()` function to `dash_app.py`
2. **Phase 2**: Update `update_animation()` callback to use new function
3. **Phase 3**: Fix `create_attack_flow_sankey()` in `graphs.py` to use `compromised_nodes`
4. **Phase 4**: Test both fixes together in dashboard

**Rollback**: Revert changes to previous function implementations if issues arise.

## Open Questions

- Should the animation also be limited to show only TOP-N most common attack paths across runs (similar to Sankey)?
- Do we need to add any unit tests for these visualization functions?
