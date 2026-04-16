## MODIFIED Requirements

### Requirement: RL Agent Inference Mode
The simulation engine SHALL support RL agent inference mode for attack execution.

#### Scenario: RL agent integration
- **WHEN** run_simulation(agent='rl', model_path) is called
- **THEN** the engine SHALL load the RL model from model_path
- **AND** use the model to select actions during simulation

#### Scenario: Action selection
- **WHEN** RL agent is used
- **THEN** the agent SHALL select actions based on current state
- **AND** action selection SHALL complete in < 100ms

#### Scenario: Hybrid mode
- **WHEN** run_simulation(agent='hybrid', rl_model_path, adaptive_config) is called
- **THEN** the engine SHALL use RL for primary decisions
- **AND** fall back to adaptive planner for edge cases

### Requirement: Performance Maintenance
The simulation engine SHALL maintain performance with RL agent.

#### Scenario: Monte Carlo with RL
- **WHEN** running 100 Monte Carlo simulations with RL agent
- **THEN** total execution time SHALL be < 10 seconds

#### Scenario: Inference latency
- **WHEN** RL agent selects an action
- **THEN** inference latency SHALL be < 100ms per action
