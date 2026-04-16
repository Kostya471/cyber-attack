## ADDED Requirements

### Requirement: RL Environment State Space
The RL environment SHALL provide a 72-dimensional continuous state space that captures all relevant attack simulation information.

#### Scenario: State space dimensions
- **WHEN** the environment is initialized with a network of 24 nodes
- **THEN** the observation space SHALL have shape (72,) with values normalized to [0, 1]
- **AND** the state SHALL include: 14 one-hot current_stage, 24 binary compromised_nodes, 24 one-hot attacker_position, 5 float detection_history, 1 normalized time_elapsed, 1 normalized remaining_budget, 3 binary critical_asset_status

#### Scenario: State encoding
- **WHEN** the simulation is at stage 3 with attacker at node 5
- **THEN** the state vector SHALL have one-hot encoding for stage 3 at positions 0-13
- **AND** SHALL have one-hot encoding for node 5 at positions 38-61

### Requirement: RL Environment Action Space
The RL environment SHALL provide a structured action space using Dict space with masked discrete actions.

#### Scenario: Action space structure
- **WHEN** the environment is initialized
- **THEN** the action space SHALL be a Dict with keys: stage (Discrete 14), technique (Discrete 90), target (Discrete 24), stealth (Discrete 2)

#### Scenario: Action masking
- **WHEN** the agent requests an invalid action (e.g., stage transition not in AttackStageGraph)
- **THEN** get_action_mask() SHALL return a mask where invalid actions are 0
- **AND** the environment SHALL handle masked actions gracefully

### Requirement: RL Environment Reward Function
The RL environment SHALL compute multi-component rewards based on attack progress.

#### Scenario: Reward calculation
- **WHEN** a step is executed in the environment
- **THEN** the reward SHALL be computed as: stage_progress_reward * 0.3 + success_reward * 0.25 + stealth_reward * 0.2 + time_penalty * 0.15 + detection_penalty * 0.1
- **AND** the reward SHALL be clipped to [-5, +5] per step

#### Scenario: Episode termination
- **WHEN** IMPACT stage is reached or max_steps (100) is exceeded
- **THEN** the episode SHALL terminate with terminated=True
- **AND** if IMPACT reached, a bonus of +10 SHALL be added to the episode reward

### Requirement: Gymnasium Interface
The RL environment SHALL implement the gymnasium.Env interface.

#### Scenario: Environment reset
- **WHEN** reset() is called
- **THEN** it SHALL return observation (np.ndarray shape 72) and info (dict)
- **AND** the simulation state SHALL be reinitialized

#### Scenario: Environment step
- **WHEN** step(action) is called
- **THEN** it SHALL return observation, reward (float), terminated (bool), truncated (bool), info (dict)
- **AND** the simulation SHALL advance by one step

#### Scenario: Environment render
- **WHEN** render() is called
- **THEN** it SHALL return None for 'ansi' mode or display for 'human' mode
