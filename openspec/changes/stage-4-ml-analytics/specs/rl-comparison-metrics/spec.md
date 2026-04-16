## ADDED Requirements

### Requirement: RL Comparison Metrics
The RL comparison metrics SHALL compare RL agent performance against baselines.

#### Scenario: Success rate comparison
- **WHEN** comparing agents
- **THEN** rl_success_rate SHALL be > adaptive_success_rate
- **AND** both SHALL be > random_success_rate

#### Scenario: Detection rate comparison
- **WHEN** comparing agents
- **THEN** rl_detection_rate SHALL be < adaptive_detection_rate
- **AND** stealth_reward for RL SHALL be higher

#### Scenario: Time to impact comparison
- **WHEN** comparing agents
- **THEN** rl_time_to_impact SHALL be < adaptive_time_to_impact
- **AND** rl_time_to_impact SHALL be < random_time_to_impact

### Requirement: Statistical Significance
The comparison metrics SHALL include statistical tests.

#### Scenario: P-value calculation
- **WHEN** running comparison
- **THEN** p-values SHALL be calculated for all metrics
- **AND** significance level = 0.05

#### Scenario: Confidence intervals
- **WHEN** running comparison
- **THEN** 95% confidence intervals SHALL be computed for all metrics

### Requirement: Performance Metrics
The metrics SHALL track standard RL performance indicators.

#### Scenario: Episode tracking
- **WHEN** running episodes
- **THEN** track: episode_reward, episode_length, success, detection_time, time_to_impact

#### Scenario: Aggregation
- **WHEN** evaluation completes
- **THEN** aggregate metrics: mean, std, min, max for all tracked indicators
