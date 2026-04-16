## Why

The dashboard visualization system has three critical bugs that make the simulation unreliable: (1) all network configurations display the same topology regardless of selection, (2) attacker profiles show identical metrics due to missing skill level mappings, and (3) time calculations measure Python execution time instead of simulated attack duration. These bugs invalidate the visual analytics and prevent meaningful comparison between scenarios.

## What Changes

- **Fix `create_network_graph()` in `dash_app.py`**: Load selected network configuration JSON instead of default network
- **Fix `skill_map` in `engine.py`**: Add all 6 skill levels (novice, medium, high, expert, apt, insider) with correct values
- **Fix `get_total_duration()` in `attack_state.py`**: Return simulated time (steps × STEP_TIME) instead of wall-clock time
- **Update attacker configs**: Change APT skill from "expert" to "apt"
- **Update scenario configs**: Add proper network configurations to phishing_campaign.json and insider_threat.json
- **Update documentation**: Fix all docs/ files with corrected implementation details

## Capabilities

### New Capabilities
- `network-config-display`: Fixes the network graph to properly load and display the selected configuration's topology
- `attacker-profile-differentiation`: Ensures each attacker profile (novice, expert, apt, insider) shows distinct metrics
- `time-calculation-fix`: Corrects duration calculation to use simulated time steps

### Modified Capabilities
- `dash-dashboard`: Network visualization component requires fixes to use selected configuration
- `attack-animation`: Animation paths depend on correct network topology
- `sankey-diagrams`: Attack flow diagrams depend on correct configuration data
- `demo-scenarios`: Scenario files need proper network configuration flags

## Impact

**Core Files:**
- `src/visualization/dash_app.py` - `create_network_graph()` function
- `src/simulator/engine.py` line 357 - `skill_map` dictionary
- `src/simulator/attack_state.py` line 180 - `get_total_duration()` method

**Config Files:**
- `configs/attackers/apt.json` - skill level field
- `configs/scenarios/phishing_campaign.json` - network configuration
- `configs/scenarios/insider_threat.json` - network configuration

**Documentation:**
- `docs/методы_v2.md` - time calculation and skill level documentation
- `docs/этапы_v2.md` - task completion status
- `docs/архитектура_v2.md` - network and attacker sections