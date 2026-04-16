## ADDED Requirements

### Requirement: Risk Prediction Model
The risk predictor SHALL predict compromise probability using Random Forest.

#### Scenario: Model initialization
- **WHEN** RiskPredictor is initialized
- **THEN** it SHALL create a Random Forest classifier and regressor
- **AND** classifier for binary prediction (compromised within N steps)
- **AND** regressor for time_to_compromise prediction

### Requirement: Feature Engineering
The risk predictor SHALL extract relevant features from network and attacker data.

#### Scenario: Feature extraction
- **WHEN** predict(network_config, attacker_profile, historical_metrics, human_factor_scores) is called
- **THEN** it SHALL extract: network_config (24 nodes), attacker_profile (10 features), historical_metrics (8 metrics), human_factor_scores (4 scores)
- **AND** total feature dimension SHALL be 46

### Requirement: Training
The risk predictor SHALL train on simulation data.

#### Scenario: Model training
- **WHEN** train(simulation_data) is called
- **THEN** it SHALL use 80/20 train/test split
- **AND** perform cross-validation with k=5
- **AND** achieve accuracy > 0.85 on test set

### Requirement: Prediction
The risk predictor SHALL provide probability estimates with confidence intervals.

#### Scenario: Binary prediction
- **WHEN** predict_compromised(features) is called
- **THEN** it SHALL return probability of compromise
- **AND** include confidence interval

#### Scenario: Time prediction
- **WHEN** predict_time_to_compromise(features) is called
- **THEN** it SHALL return estimated time steps
- **AND** include confidence interval

### Requirement: Model Persistence
The risk predictor SHALL save and load models.

#### Scenario: Model save
- **WHEN** save(path) is called
- **THEN** it SHALL save both classifier and regressor to path

#### Scenario: Model load
- **WHEN** load(path) is called
- **THEN** it SHALL load both models from path
