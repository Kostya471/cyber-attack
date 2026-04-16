## ADDED Requirements

### Requirement: Complete skill level mapping in engine
The `skill_map` in `engine.py` SHALL include all 6 skill levels with correct numeric values: novice=0.3, medium=0.5, high=0.7, expert=0.85, apt=0.95, insider=0.90.

#### Scenario: All skill levels map to correct values
- **WHEN** simulation runs with any attacker profile
- **THEN** skill_map returns the correct value: novice→0.3, medium→0.5, high→0.7, expert→0.85, apt→0.95, insider→0.90

### Requirement: Attacker profiles show distinct metrics
Each attacker profile SHALL produce statistically distinct simulation metrics based on its skill level.

#### Scenario: Novice shows lowest success rate
- **WHEN** simulation runs with "novice" attacker profile
- **THEN** MTTC (Mean Time To Compromise) is 40-50 seconds and success rate is 5-15%

#### Scenario: Expert shows moderate metrics
- **WHEN** simulation runs with "expert" attacker profile
- **THEN** MTTC is 20-30 seconds and success rate is 30-50%

#### Scenario: APT shows highest success rate
- **WHEN** simulation runs with "apt" attacker profile
- **THEN** MTTC is 15-25 seconds and success rate is 50-70%

#### Scenario: Insider shows fastest compromise
- **WHEN** simulation runs with "insider" attacker profile
- **THEN** MTTC is 10-20 seconds and success rate is 60-80%

### Requirement: APT config uses correct skill level
The `configs/attackers/apt.json` SHALL use `"skill": "apt"` instead of `"skill": "expert"` to match the skill_map.

#### Scenario: APT config has correct skill
- **WHEN** apt.json attacker configuration is loaded
- **THEN** skill value is "apt" and maps to 0.95