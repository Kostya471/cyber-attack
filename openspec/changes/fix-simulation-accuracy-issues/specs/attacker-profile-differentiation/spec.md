## ADDED Requirements

### Requirement: Skill map SHALL include all attacker skill levels
The system SHALL maintain a `skill_map` in `engine.py` that includes skill levels: novice (0.3), low (0.3), medium (0.5), high (0.7), expert (0.85), apt (0.95), and insider (0.90).

#### Scenario: APT profile uses distinct skill value
- **WHEN** an APT profile attacker is evaluated
- **THEN** the skill multiplier SHALL be 0.95

#### Scenario: Insider profile uses distinct skill value
- **WHEN** an insider profile attacker is evaluated
- **THEN** the skill multiplier SHALL be 0.90

### Requirement: All four attacker profiles SHALL produce distinct success rates
The system SHALL generate different success rate metrics for novice, expert, APT, and insider profiles based on their respective skill multipliers.

#### Scenario: Different profiles show different metrics
- **WHEN** the same scenario is run with each of the four attacker profiles
- **THEN** each profile SHALL produce a distinct success rate metric
