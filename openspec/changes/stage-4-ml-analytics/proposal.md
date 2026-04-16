## Why

The current adaptive planner uses rule-based learning (exponential moving average) for attack optimization. To achieve scientific novelty and publication-quality results per the Stage 4 specification in этапы_v2.md, we need to implement Reinforcement Learning (RL) that provides adaptive attack optimization beyond rule-based methods, enables risk prediction, and generates research-ready analytics for scientific publications.

## What Changes

- Add RL environment (Gymnasium) for attack simulation training
- Implement PPO agent (stable-baselines3) for adaptive attack optimization
- Create training pipeline with checkpointing and TensorBoard logging
- Add risk prediction model using Random Forest for compromise probability
- Implement scientific report generator with LaTeX/PDF support
- Add CLI commands: train, run (with --agent rl), predict, report
- Update requirements.txt with ML dependencies (stable-baselines3, gymnasium, torch, scikit-learn)
- Add 30+ new tests for RL and prediction components

## Capabilities

### New Capabilities

- `rl-environment`: Gymnasium environment for RL training with 72-dimensional state space and masked discrete action space
- `ppo-agent`: PPO agent wrapper with load/save/inference capabilities
- `training-pipeline`: Automated RL training with checkpointing and evaluation
- `risk-predictor`: Random Forest model for risk prediction with confidence intervals
- `report-generator`: Scientific report generation with LaTeX support
- `rl-comparison-metrics`: Metrics for comparing RL vs Adaptive vs Random agents
- `onnx-export`: Model export in ONNX format for portability

### Modified Capabilities

- `simulation-engine`: Add RL agent inference mode support
- `security-metrics`: Add RL comparison metrics

## Impact

**Affected Code:**
- New files: src/ml/environment.py, src/ml/attacker_agent.py, src/ml/training.py, src/ml/predictor.py, src/visualization/reports.py
- Updated files: src/main.py, src/metrics/security.py, src/simulator/engine.py, requirements.txt

**Dependencies Added:**
- stable-baselines3>=2.0.0
- gymnasium>=0.29.0
- torch>=2.0.0
- scikit-learn>=1.3.0

**APIs:**
- CyberAttackEnv (gymnasium.Env) - RL environment
- PPOAttackerAgent - RL agent wrapper
- TrainingPipeline - Training orchestration
- RiskPredictor - ML prediction
- ReportGenerator - Report generation
