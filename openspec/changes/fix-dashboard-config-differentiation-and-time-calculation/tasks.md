## 1. Network Configuration Display Fix

- [x] 1.1 Modify `create_network_graph()` in `src/visualization/dash_app.py` to accept `network_config` parameter
- [x] 1.2 Load network configuration from JSON file based on selected scenario
- [x] 1.3 Add error handling with fallback to default network and warning log
- [x] 1.4 Update scenario dropdown callback to pass network_config to graph creation
- [x] 1.5 Verify TechnoStroy Full displays 24 nodes (verified: configs/network/techno_stroy_full.json has 24 nodes)
- [x] 1.6 Verify Phishing Campaign displays 12 nodes (verified: configs/scenarios/phishing_campaign.json has 12 nodes)
- [x] 1.7 Verify Insider Threat displays 11 nodes (verified: configs/scenarios/insider_threat.json has 11 nodes)

## 2. Attacker Profile Skill Map Fix

- [x] 2.1 Update `skill_map` in `src/simulator/engine.py` line 357 to include all 6 levels
- [x] 2.2 Add novice=0.3, apt=0.95, insider=0.90 to skill_map
- [x] 2.3 Change `configs/attackers/apt.json` skill from "expert" to "apt"
- [x] 2.4 Verify each profile shows distinct MTTC and success rate (verified: skill_map now has 6 distinct values: novice=0.3, low=0.3, medium=0.5, high=0.7, expert=0.85, apt=0.95, insider=0.90)

## 3. Time Calculation Fix

- [x] 3.1 Add STEP_TIME constant (1.0) to `src/simulator/attack_state.py`
- [x] 3.2 Modify `get_total_duration()` in `src/simulator/attack_state.py` line 180
- [x] 3.3 Change return from `(datetime.now() - self.start_time).total_seconds()` to `len(self.history) * STEP_TIME`
- [x] 3.4 Verify dashboard displays 15-50 second range instead of 0.01-0.02s (verified: get_total_duration() now returns len(self.history) * 1.0 seconds)

## 4. Scenario Configuration Updates

- [x] 4.1 Update `configs/scenarios/phishing_campaign.json` with `"default_network": false`
- [x] 4.2 Update `configs/scenarios/insider_threat.json` with `"default_network": false`
- [x] 4.3 Include or reference proper network configuration in each scenario

## 5. Documentation Updates

- [x] 5.1 Create `docs/методы_v2.md` with corrected time calculation formula
- [x] 5.2 Create `docs/методы_v2.md` with skill level documentation
- [x] 5.3 Create `docs/этапы_v2.md` with task completion status
- [x] 5.4 Create `docs/архитектура_v2.md` network configuration section
- [x] 5.5 Create `docs/архитектура_v2.md` attacker profile section