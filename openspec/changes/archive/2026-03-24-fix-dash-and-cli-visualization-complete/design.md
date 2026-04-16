## Context

The cyber attack simulator has a visualization system with two main components: a CLI animation generator (`animator.py`) and a Dash dashboard (`dash_app.py`). Both should display attack progression through a network, showing how an attacker moves from initial compromise to critical assets.

**Current State:**
- CLI animation generates HTML with 50 frames, but all frames are visually identical (all nodes red simultaneously)
- Dashboard shows a static network graph with all nodes red, no animation progression
- Browser console shows Cytoscape deprecation warning about `label` property for `width`
- Critical Asset Exposure metric displays raw counts like "112/100" instead of percentage
- Attack Flow Sankey diagram shows "No attack path data available"

**Root Cause Analysis:**
The simulation results contain `attack_path` and `compromised_nodes` arrays that describe the attack progression step-by-step. However, the visualization code does not extract this data and create frame-by-frame progression. Instead, it renders a static graph showing all nodes as compromised simultaneously.

**Constraints:**
- Dash 4.x API (not Dash 2.x)
- Plotly 6.x
- Python 3.14.3
- Must maintain backward compatibility with existing simulation results structure

## Goals / Non-Goals

**Goals:**
- Create frame-by-frame animation where each frame shows progressive compromise (Frame 1: 1 node red, Frame 50: all compromised nodes red)
- Fix all visualization bugs in a single coordinated change
- Ensure CLI and dashboard animations are consistent in behavior

**Non-Goals:**
- Not adding new visualization capabilities beyond fixing existing bugs
- Not changing the simulation engine or how attack paths are generated
- Not modifying the data model for simulation results

## Decisions

### Decision 1: Frame-by-Frame Animation Data Structure

**Choice:** Create frames by iterating through `attack_path` array, where each frame shows nodes compromised up to that point.

**Rationale:** The `attack_path` array from simulation results already contains the correct sequence of compromised nodes. Iterating through it frame-by-frame is the most direct fix. Alternative approaches like creating synthetic progression would be more complex and less accurate.

**Implementation:**
```
For each index i in attack_path:
    current_compromised = attack_path[:i+1]
    Frame i shows nodes in current_compromised as red, others as green
```

### Decision 2: Extract Attack Path from Simulation Results

**Choice:** Look for `attack_path` in successful simulation runs, fall back to `compromised_nodes` if not present.

**Rationale:** Simulation results structure has `results[]` array where each result has `success`, `attack_path`, and `compromised_nodes` fields. The first successful run's `attack_path` provides the most accurate attack progression.

**Data Flow:**
```
simulation_results → results[0].attack_path → attack_path array → frames
```

### Decision 3: Cytoscape Style Update

**Choice:** Replace deprecated `width` property with `node-size` and add explicit `background-color` and `border-width` properties.

**Rationale:** Cytoscape.js deprecated `label` for `width`. The correct approach is using `node-size` for sizing and explicit background/border properties for visual clarity.

### Decision 4: Critical Asset Exposure Formatting

**Choice:** Calculate percentage as `(compromised_count / total_runs * 100)` and display as "X%" with optional "(N/M assets)" subtitle.

**Rationale:** The metric represents exposure rate across multiple runs. Displaying as percentage is more intuitive than raw fraction.

### Decision 5: Sankey Data Extraction

**Choice:** Build Sankey from all attack paths in results, counting node occurrences and transitions between nodes.

**Rationale:** Aggregating all attack paths across runs shows common attack flows through the network, which is more informative than a single path.

## Risks / Trade-offs

**[Risk]** Animation HTML file size may increase significantly (from ~20KB to 100-500KB)
→ **Mitigation:** This is expected and acceptable. Larger file size confirms frames contain different data. If file size becomes problematic, could compress frame data or reduce total frames.

**[Risk]** Browser performance with 50+ animation frames
→ **Mitigation:** Frame data is simple (node colors and positions). Plotly's animation system handles this efficiently. If performance issues arise, could reduce frames per second (fps) parameter.

**[Risk]** Breaking existing simulation results that don't have `attack_path` field
→ **Mitigation:** Code already has fallback to `compromised_nodes`. Will also add explicit fallback to empty array with warning message.

**[Risk]** Dash callback complexity increases
→ **Mitigation:** Extracting animation data is straightforward data transformation. No new callback chains needed.

## Migration Plan

**Phase 1: Fix CLI Animation (Highest Priority)**
1. Modify `create_animation()` in `animator.py`
2. Add `_extract_attack_path()` helper method
3. Add `_create_frame()` helper method  
4. Test with `python src/main.py animate --output test.html`
5. Verify frame progression using browser DevTools or file size

**Phase 2: Fix Dashboard Animation**
1. Modify callback in `dash_app.py` to extract animation frames
2. Update animation component to receive frame data
3. Test with `python src/main.py dashboard --debug`

**Phase 3: Fix Remaining Issues**
1. Update Cytoscape styles in `components.py`
2. Fix metric formatting in `components.py` or `dash_app.py`
3. Update Sankey generation in `graphs.py`

**Rollback:** If issues arise, revert changes to visualization files. No database or external state changes.

## Open Questions

1. **Optimal frame count:** Should animation always have 50 frames, or should it match actual `attack_path` length?
   - Current approach: Use actual attack_path length (typically 5-20 steps), capped at 50

2. **Frame rate:** Should fps be configurable or fixed at 2?
   - Current approach: Keep fps=2 as default, allow override via CLI argument

3. **Edge highlighting:** Should attack edges (connections between compromised nodes) be highlighted?
   - Current approach: Yes, highlight current attack edge in red for clarity
