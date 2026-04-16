# Known Issues - Stage 6

## Category A - Critical (Application Crashes)

No Category A issues remaining. All critical issues have been fixed.

| ID | Issue | File | Status | Notes |
|----|-------|------|--------|-------|
| A1 | CLI import failure: `python src/main.py` failed with `ModuleNotFoundError: No module named 'src'` | src/main.py | Fixed | Added sys.path modification to handle both direct execution and module execution |
| A2 | Demo scenarios crashed with Pydantic validation errors - nodes missing required fields (hostname, ip_address, operating_system), edges using 'target' instead of 'destination' | configs/scenarios/demo/*.json | Fixed | Updated all demo scenarios to use new Pydantic model format |
| A3 | Animation generation crashed with `KeyError: 'id'` | src/visualization/animator.py | Fixed | Updated to support both old format (id) and new format (hostname) |

## Category B - High (Features Not Working As Intended)

No Category B issues remaining. All high priority issues have been fixed.

| ID | Issue | File | Status | Notes |
|----|-------|------|--------|-------|
| B1 | Attacker profiles missing 'skill' field required by SimulationEngine | configs/attackers/novice.json, expert.json, insider.json | Fixed | Added 'skill' field to all attacker profiles |
| B2 | Animation generation failed with deprecated plotly property `titlefont_size` | src/visualization/animator.py | Fixed | Updated to use new plotly API: `title=dict(text=..., font=dict(size=...))` |
| B3 | Animation generation failed when edges used 'target' instead of 'destination' | src/visualization/animator.py | Fixed | Updated to support both old format (target) and new format (destination) |
| B4 | Dashboard server failed with `ObsoleteAttributeException: app.run_server has been replaced by app.run` | src/visualization/dash_app.py | Fixed | Updated to use new Dash API: `app.run()` instead of `app.run_server()` |

## Category C - Medium (Minor Functionality Issues)

No Category C issues identified during this validation.

| ID | Issue | File | Status | Notes |
|----|-------|------|--------|-------|
| C1 | Dash, plotly, networkx, pandas not pre-installed | requirements.txt | Fixed | Dependencies verified and installed |

## Category D - Low (Cosmetic/UI Issues)

No Category D issues identified during this validation.

## Resolved Issues Summary

### Fixed in Stage 6

1. **CLI Import Path Issue** (A1 → Fixed)
   - Root cause: main.py used absolute imports without adjusting sys.path
   - Fix: Added sys.path modification at the top of main.py
   - Impact: CLI now works with both `python src/main.py` and `python -m src.main`

2. **Demo Scenario Format Mismatch** (A2 → Fixed)
   - Root cause: Demo scenarios used old format (id, zone, type for nodes; target for edges)
   - Fix: Updated all 4 demo scenarios to new format (hostname, ip_address, operating_system; destination)
   - Impact: All demo commands now run without crashes

3. **Animator KeyError** (A3 → Fixed)
   - Root cause: animator.py expected `node["id"]` but new format uses `node["hostname"]`
   - Fix: Made code backward compatible to handle both formats
   - Impact: Animation generation works with both old and new node formats

4. **Missing 'skill' Field** (B1 → Fixed)
   - Root cause: SimulationEngine requires 'skill' field but novice/expert/insider profiles only had 'skill_level'
   - Fix: Added 'skill' field to all affected attacker profiles
   - Impact: Demo scenarios now run without "skill missing" validation errors

5. **Deprecated Plotly API** (B2 → Fixed)
   - Root cause: Newer plotly versions removed `titlefont_size` property
   - Fix: Updated to use `title=dict(text=..., font=dict(size=...))`
   - Impact: Animation generation now works with plotly 6.x

6. **Deprecated Dash API** (B4 → Fixed)
   - Root cause: Dash 3.x replaced `app.run_server()` with `app.run()`
   - Fix: Updated to use `app.run(debug=debug, host=host, port=port)`
   - Impact: Dashboard server now starts without ObsoleteAttributeException

## Notes

- All fixes modify source code, not tests
- All Category A (3 issues) and Category B (4 issues) have been resolved
- System is now ready for demo use
