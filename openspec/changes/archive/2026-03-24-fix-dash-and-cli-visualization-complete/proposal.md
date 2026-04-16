## Why

The dashboard and CLI animation visualizations have critical bugs that make demonstrations ineffective. The CLI animation generates 50 frames that are all identical (all nodes red), defeating the purpose of showing attack progression. The dashboard shows a static graph instead of animated attack progression. Additional issues include incorrect metric formatting and empty Sankey diagrams.

These issues significantly impact demonstration quality and professional presentation of the cyber attack simulator. Without fixes, the visualization system cannot effectively communicate attack progression through a network.

## What Changes

1. **CLI Animation Frame Generation** - Fix `animator.py` to create frame-by-frame progression where each frame shows incrementally more nodes being compromised as the attack advances

2. **Dashboard Attack Animation** - Fix `dash_app.py` callback to extract attack path and pass frame-by-frame data to the animation component

3. **Cytoscape Style Warning** - Fix deprecated `label` property used for `width` in `components.py` network graph styles

4. **Critical Asset Exposure Formatting** - Fix metric display to show percentage (e.g., "0%") instead of raw count (e.g., "112/100")

5. **Attack Flow Sankey Data** - Fix `graphs.py` to extract attack path from simulation results and populate Sankey diagram

## Capabilities

### New Capabilities
- `cli-animation-fix`: Fix frame-by-frame animation showing progressive network compromise
- `dashboard-animation-fix`: Fix dashboard attack animation callback to pass proper frame data
- `cytoscape-style-fix`: Update Cytoscape styles to use non-deprecated properties
- `metric-formatting-fix`: Format critical asset exposure as percentage
- `sankey-data-fix`: Extract and display attack path data in Sankey diagram

### Modified Capabilities
- None - these are bug fixes to existing visualization functionality

## Impact

### Files to Modify
- `src/visualization/animator.py` - CLI animation frame generation
- `src/visualization/dash_app.py` - Dashboard callback and animation data extraction
- `src/visualization/components.py` - Cytoscape styles and metric formatting
- `src/visualization/graphs.py` - Sankey diagram data extraction

### Dependencies
- Dash 4.x
- Plotly 6.x
- Cytoscape (latest)
- Python 3.14.3

### Expected Outcomes
- CLI animation HTML file size increases from ~20KB (static) to 100-500KB (animated with frames)
- Frame 1 shows only initial compromise, Frame 50 shows all compromised nodes
- No Cytoscape deprecation warnings in browser console
- Critical Asset Exposure displays as "0%" not "112/100"
- Attack Flow Sankey shows attack path diagram instead of "No data available"
