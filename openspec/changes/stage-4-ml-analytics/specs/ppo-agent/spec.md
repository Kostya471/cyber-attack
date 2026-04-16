## ADDED Requirements

### Requirement: PPO Agent Initialization
The PPO agent SHALL be a wrapper around stable-baselines3 PPO with proper configuration.

#### Scenario: Agent initialization
- **WHEN** PPOAttackerAgent is initialized with config
- **THEN** it SHALL create a PPO model with policy=MultiInputPolicy
- **AND** learning_rate=3e-4, n_steps=2048, batch_size=64, n_epochs=10
- **AND** gamma=0.99, gae_lambda=0.95, clip_range=0.2

#### Scenario: Action prediction
- **WHEN** predict(observation) is called
- **THEN** it SHALL return action and state (for recurrent policies)
- **AND** inference SHALL complete in < 100ms

### Requirement: Model Persistence
The PPO agent SHALL support saving and loading models.

#### Scenario: Model save
- **WHEN** save(path) is called
- **THEN** it SHALL save the model to the specified path in stable-baselines3 format
- **AND** the file SHALL have .zip extension

#### Scenario: Model load
- **WHEN** load(path) is called
- **THEN** it SHALL load the model from the specified path
- **AND** the model SHALL be ready for inference immediately

### Requirement: Action Masking Support
The PPO agent SHALL support action masking for valid action selection.

#### Scenario: Masked prediction
- **WHEN** predict(observation, action_mask) is called
- **THEN** it SHALL use the action mask to filter invalid actions
- **AND** return only valid actions

### Requirement: Hyperparameter Configuration
The PPO agent SHALL accept configurable hyperparameters.

#### Scenario: Custom hyperparameters
- **WHEN** agent is initialized with custom config
- **THEN** it SHALL override default PPO hyperparameters
- **AND** ent_coef=0.01, vf_coef=0.5, max_grad_norm=0.5
