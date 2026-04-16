## Why

The simulation engine has critical accuracy bugs causing incorrect time calculations and undifferentiated attacker profiles. The Mean Time To Compromise (MTTC) displays wall-clock time (0.01-0.02s) instead of simulated time (15-50 seconds), making the dashboard useless for evaluating security scenarios. Additionally, the skill_map is missing critical attacker skill levels, causing all profiles to show identical success rates.

## What Changes

1. **Fix Time Calculation** (`src/simulator/attack_state.py`): Return simulated time instead of wall-clock time in `get_total_duration()`
2. **Expand Skill Map** (`src/simulator/engine.py`): Add missing "apt" and "insider" skill levels to differentiate attacker profiles
3. **Fix APT Profile** (`configs/attackers/apt.json`): Correct skill field from "expert" to "apt"
4. **Fix Scenario Network Loading** (`configs/scenarios/*.json`): Add `"default_network": false` flag to enable custom network topologies

## Capabilities

### New Capabilities
- `simulation-timing-fix`: Fix time calculation to use simulated steps instead of wall-clock time
- `attacker-profile-differentiation`: Expand skill_map to include all attacker skill levels for distinct success rate metrics

### Modified Capabilities
<!-- No existing spec-level behavior changes - these are bug fixes to existing functionality -->

## Impact

- **Files Modified**:
  - `src/simulator/attack_state.py` - Time calculation fix
  - `src/simulator/engine.py` - Skill map expansion
  - `configs/attackers/apt.json` - Skill field correction
  - `configs/scenarios/phishing_campaign.json` - Network flag
  - `configs/scenarios/insider_threat.json` - Network flag
- **Dashboard Output**: MTTC will display 15-50 seconds instead of 0.01-0.02 seconds
- **Attacker Profiles**: 4 distinct profiles (novice, expert, APT, insider) will show differentiated success rates
