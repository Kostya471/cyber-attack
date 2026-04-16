## Context

The simulation engine calculates attack success metrics for security scenarios. Currently, there are four critical bugs preventing accurate simulation results:

1. **Time Calculation Bug**: `get_total_duration()` returns wall-clock time (0.01-0.02s) instead of simulated time (15-50 seconds)
2. **Skill Map Incomplete**: Missing "apt" and "insider" skill levels, causing all attacker profiles to show identical success rates
3. **APT Profile Config**: Uses "expert" skill instead of "apt" 
4. **Scenario Network Loading**: Missing `default_network: false` flag preventing custom network topologies from loading

## Goals / Non-Goals

**Goals:**
- Fix MTTC to display simulated time (15-50 seconds) instead of wall-clock time
- Ensure all 4 attacker profiles show distinct success rates
- Enable custom network topologies for phishing_campaign (12 nodes) and insider_threat (11 nodes) scenarios
- Eliminate validation errors in dashboard

**Non-Goals:**
- No new features or capabilities being added
- No changes to simulation algorithms or attack logic
- No API changes or interface modifications

## Decisions

### 1. Time Calculation Fix
**Decision**: Calculate duration based on simulation step count rather than wall-clock time

**Rationale**: The simulation runs in discrete steps defined by `STEP_TIME`. The `history` array tracks all steps taken. Multiplying step count by `STEP_TIME` gives accurate simulated duration.

**Alternative**: Add a separate `simulated_start_time` tracking variable. Rejected - adds unnecessary complexity and state management.

### 2. Skill Map Expansion
**Decision**: Add "apt" (0.95) and "insider" (0.90) to existing skill_map

**Rationale**: Maintains consistency with existing skill level structure. Values chosen to reflect:
- APT: Highest skill (0.95) - sophisticated, nation-state level attackers
- Insider: High skill (0.90) - trusted insider with knowledge of systems

**Alternative**: Different value ranges. Rejected - existing scale (0.3-0.85) suggests linear progression; new values fit naturally.

### 3. Skill Field Correction
**Decision**: Change `apt.json` skill field from "expert" to "apt"

**Rationale**: Profile name is "apt" so skill should match for consistency and proper profile differentiation.

### 4. Network Loading Flag
**Decision**: Add `"default_network": false` to scenario configs

**Rationale**: The flag explicitly tells the engine to load the custom network defined in the scenario rather than falling back to a default network. This is a standard pattern in the configuration system.

## Risks / Trade-offs

- **Risk**: Changing time calculation could affect downstream consumers expecting the old format
  - **Mitigation**: This is a bug fix; old format was mathematically incorrect. Dashboard should adapt.

## Migration Plan

1. Apply all four fixes atomically
2. Run `python src/main.py dashboard --debug` to verify
3. Validate MTTC shows 15-50 second range
4. Verify each scenario loads correct network topology
5. Rollback individual files if needed - changes are independent

## Open Questions

None - all fixes are well-defined and low-risk.
