## 1. Time Calculation Fix

- [ ] 1.1 Modify `get_total_duration()` in `src/simulator/attack_state.py` to return `len(self.history) * STEP_TIME` instead of wall-clock time

## 2. Skill Map Expansion

- [ ] 2.1 Add "apt" (0.95) and "insider" (0.90) entries to `skill_map` in `src/simulator/engine.py`

## 3. APT Profile Configuration

- [ ] 3.1 Change skill field from "expert" to "apt" in `configs/attackers/apt.json`

## 4. Scenario Network Loading

- [ ] 4.1 Add `"default_network": false` to `configs/scenarios/phishing_campaign.json`
- [ ] 4.2 Add `"default_network": false` to `configs/scenarios/insider_threat.json`

## 5. Verification

- [ ] 5.1 Run `python src/main.py dashboard --debug`
- [ ] 5.2 Verify MTTC displays 15-50 seconds range
- [ ] 5.3 Verify all 4 attacker profiles show distinct success rates
- [ ] 5.4 Verify Phishing Campaign loads 12-node network
- [ ] 5.5 Verify Insider Threat loads 11-node network
- [ ] 5.6 Confirm no validation errors in dashboard
