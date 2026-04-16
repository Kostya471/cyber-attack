## Context

The dashboard visualization system displays cyber attack simulations with network topology graphs, attack animations, and Sankey flow diagrams. Three critical bugs prevent correct operation:

1. **Network Config Bug**: `create_network_graph()` in `dash_app.py` loads a default hardcoded network instead of the user-selected configuration. All three scenarios (TechnoStroy Full, Phishing Campaign, Insider Threat) show identical 24-node graphs.

2. **Skill Map Bug**: `engine.py` line 357 `skill_map` only contains `["low", "medium", "high", "expert"]` but attacker profiles use `["novice", "expert", "apt", "insider"]`. Unrecognized levels fallback to 0.5, making profiles indistinguishable.

3. **Time Calculation Bug**: `attack_state.py` line 180 `get_total_duration()` returns wall-clock time `(datetime.now() - self.start_time).total_seconds()` which is 0.01-0.02s, instead of simulated attack time.

## Goals / Non-Goals

**Goals:**
- Each network configuration displays its unique topology (TechnoStroy Full: 24 nodes, Phishing Campaign: 12 nodes, Insider Threat: 11 nodes)
- All 4 attacker profiles show statistically distinct metrics based on skill level
- Time duration shows simulated time (steps × STEP_TIME) not execution time
- All affected documentation files updated to reflect fixes

**Non-Goals:**
- Not redesigning the visualization architecture
- Not adding new features beyond bug fixes
- Not changing the simulation engine logic beyond skill_map and time calculation

## Decisions

### Decision 1: Network Graph Configuration Loading

**Problem**: `create_network_graph()` accepts no parameters and loads hardcoded default network.

**Solution**: Modify `create_network_graph()` to accept `network_config` parameter. When a scenario is selected, load the corresponding network configuration JSON file instead of default.

**Alternative Considered**: Store network config in global state. Rejected - explicit parameter is cleaner and more testable.

### Decision 2: Complete Skill Level Mapping

**Problem**: `skill_map` in `engine.py` is incomplete, causing fallback to 0.5 for unknown skill levels.

**Solution**: Expand `skill_map` to include all 6 levels with correct values:
```python
skill_map = {
    "novice": 0.3,
    "low": 0.3,
    "medium": 0.5,
    "high": 0.7,
    "expert": 0.85,
    "apt": 0.95,
    "insider": 0.90
}
```

### Decision 3: Simulated Time Calculation

**Problem**: `get_total_duration()` uses wall-clock time instead of simulated time.

**Solution**: Change `get_total_duration()` to return `len(self.history) × STEP_TIME` where STEP_TIME = 1.0 second per step from `engine.py`.

**Code Change**:
```python
STEP_TIME = 1.0  # seconds per simulation step

def get_total_duration(self):
    return len(self.history) * STEP_TIME
```

### Decision 4: Scenario Network Configuration

**Problem**: `phishing_campaign.json` and `insider_threat.json` don't specify which network to use.

**Solution**: Add `"default_network": false` flag and embed or reference network configuration in each scenario file.

## Risks / Trade-offs

- [Risk] Changing time calculation may break existing tests that expect fast execution → Mitigation: Update test assertions to expect simulated duration range (15-50s)
- [Risk] Network config loading may fail if JSON is malformed → Mitigation: Add try/except with fallback to default network and log warning
- [Risk] Skill level changes affect simulation difficulty → Mitigation: Verify metrics match expected ranges in acceptance criteria

## Open Questions

1. Should we validate that the loaded network config matches the scenario's expected node count?
2. Do we need to version the skill_map values, or is the current mapping final?
3. Should STEP_TIME be configurable per-scenario or remain constant?