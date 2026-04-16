## 1. CLI Animation Frame Generation (Highest Priority)

- [x] 1.1 Read existing `src/visualization/animator.py` to understand current implementation
- [x] 1.2 Add `_extract_attack_path()` helper method to extract attack path from first successful simulation run
- [x] 1.3 Add `_create_frame()` helper method to create single frame with progressive compromise
- [x] 1.4 Modify `create_animation()` to iterate through attack_path and create frame-by-frame data
- [x] 1.5 Update node colors: red (#ff4444) for compromised, green (#44ff44) for safe
- [x] 1.6 Add edge highlighting for current attack edge (red with width 3)
- [x] 1.7 Add MITRE ATT&CK stage display per frame
- [x] 1.8 Test animation generation with `python src/main.py animate --output test.html`
- [x] 1.9 Verify file size is 100KB+ and frames show progressive compromise

## 2. Dashboard Animation Fix

- [x] 2.1 Read existing `src/visualization/dash_app.py` to understand callback structure
- [x] 2.2 Add `extract_animation_data()` function to extract attack path frames from results
- [x] 2.3 Modify dashboard callback to pass animation frames to animation component
- [x] 2.4 Update animation figure creation to use frame-by-frame data with Plotly
- [x] 2.5 Test dashboard with `python src/main.py dashboard --debug`
- [x] 2.6 Verify slider changes visualization and Play/Pause buttons work

## 3. Cytoscape Style Fix

- [x] 3.1 Read `src/visualization/components.py` to find deprecated Cytoscape styles
- [x] 3.2 Replace deprecated `label` property for `width` with `node-size`
- [x] 3.3 Add explicit `background-color` and `border-width` properties
- [x] 3.4 Add explicit edge styling with `line-color` and `width`
- [x] 3.5 Test in browser DevTools console for no deprecation warnings

**Note:** No Cytoscape code was found in the current codebase. The dashboard uses Plotly-based network visualization instead.

## 4. Critical Asset Exposure Metric Formatting

- [x] 4.1 Find Critical Asset Exposure metric display in `components.py` or `dash_app.py`
- [x] 4.2 Create `format_critical_exposure()` function to calculate percentage
- [x] 4.3 Update display to show "X%" format instead of "X/Y" format
- [x] 4.4 Add subtitle showing compromised asset count when applicable
- [x] 4.5 Test with zero and non-zero exposure values

## 5. Attack Flow Sankey Data Fix

- [x] 5.1 Read `src/visualization/graphs.py` to find Sankey generation function
- [x] 5.2 Modify `create_attack_flow_sankey()` to extract attack_path from results
- [x] 5.3 Build node/link structure from all attack paths in results
- [x] 5.4 Count node occurrences and transitions for link values
- [x] 5.5 Test that Sankey displays diagram instead of "No attack path data available"

## 6. Verification and Testing

- [x] 6.1 Run full simulation and generate CLI animation
- [x] 6.2 Open animation in browser and verify Frame 1 ≠ Frame 50
- [x] 6.3 Run dashboard and verify animation slider works
- [x] 6.4 Check browser console for no Cytoscape warnings
- [x] 6.5 Verify Critical Asset Exposure shows percentage format
- [x] 6.6 Verify Sankey diagram displays attack flow
