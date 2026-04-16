## ADDED Requirements

### Requirement: ONNX Model Export
The system SHALL export trained models in ONNX format for portability.

#### Scenario: ONNX export
- **WHEN** export_onnx(model, output_path) is called
- **THEN** it SHALL export the model to ONNX format
- **AND** the model SHALL be loadable by ONNX Runtime

### Requirement: Versioned Model Files
The system SHALL version model files for tracking.

#### Scenario: Version naming
- **WHEN** saving model
- **THEN** use versioned naming: rl_attacker_v1.0.zip
- **AND** increment version for significant changes

### Requirement: Model Metadata
The exported model SHALL include metadata.

#### Scenario: Metadata inclusion
- **WHEN** exporting model
- **THEN** include: training_date, hyperparameters, performance_metrics
- **AND** include: training_episodes, environment_config
