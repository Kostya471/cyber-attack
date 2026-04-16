## ADDED Requirements

### Requirement: Training Pipeline Initialization
The training pipeline SHALL orchestrate RL training with proper configuration.

#### Scenario: Pipeline initialization
- **WHEN** TrainingPipeline is initialized with env and config
- **THEN** it SHALL store the environment and configuration
- **AND** initialize the PPO model if not provided

### Requirement: Model Training
The training pipeline SHALL train the PPO model with checkpointing.

#### Scenario: Training execution
- **WHEN** train(total_timesteps=1_000_000) is called
- **THEN** it SHALL train the PPO model for the specified timesteps
- **AND** save checkpoints every 100_000 steps
- **AND** log metrics to TensorBoard

#### Scenario: Checkpoint saving
- **WHEN** checkpoint interval is reached during training
- **THEN** the model SHALL be saved to models/rl_attacker_step_{n}.zip
- **AND** training metrics SHALL be logged

### Requirement: Evaluation
The training pipeline SHALL evaluate the trained model.

#### Scenario: Evaluation execution
- **WHEN** evaluate(n_episodes=100) is called
- **THEN** it SHALL run n_episodes using the current model
- **AND** return mean reward, success rate, detection rate, time to impact

#### Scenario: Comparison with baselines
- **WHEN** evaluate is called
- **THEN** it SHALL compare RL agent vs AdaptiveAttackPlanner vs RandomAgent
- **AND** return comparison metrics: rl_success_rate > adaptive_success_rate, rl_detection_rate < adaptive_detection_rate

### Requirement: Early Stopping
The training pipeline SHALL implement early stopping.

#### Scenario: Early stopping trigger
- **WHEN** no improvement for 100 episodes
- **THEN** training SHALL stop early
- **AND** best model SHALL be restored
