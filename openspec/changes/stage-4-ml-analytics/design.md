## Context

The cyber attack simulator has completed Stages 1-3 with 100+ passing tests, establishing a foundation with Monte Carlo simulation at 2.56 seconds for 100 runs. The current adaptive planner uses rule-based learning (exponential moving average). Stage 4 introduces Reinforcement Learning to achieve scientific novelty and publication-quality results per the этапы_v2.md specification.

**Current State:**
- Stage 1: Core simulation engine with attack stages and network modeling
- Stage 2: Detection model and exploitation probability
- Stage 3: Human factors (user behavior, phishing, insider threats)
- Adaptive planner uses exponential moving average for learning

**Constraints:**
- Must maintain existing Stage 1-3 performance (< 10 seconds for 100 Monte Carlo runs)
- RL training must complete 1000 episodes in < 5 minutes
- RL inference must be < 100ms per action
- Must integrate with existing AttackState, AttackAction, AttackAttempt from src/simulator/attack_state.py

**Stakeholders:**
- Security researchers requiring publication-quality analytics
- Penetration testers needing adaptive attack optimization
- ML researchers evaluating RL in cybersecurity domain

## Goals / Non-Goals

**Goals:**
- Implement RL environment (Gymnasium) with 72-dimensional state space
- Train PPO agent achieving higher success rate than Adaptive planner
- Create risk prediction model with > 0.85 accuracy
- Generate scientific reports with statistical significance (p-values)
- Maintain backward compatibility with existing Stage 1-3 components

**Non-Goals:**
- Real-time network defense (attack simulation only)
- Federated learning or distributed training
- Adversarial robustness testing
- Model interpretation/Explainability beyond feature importance

## Decisions

### 1. RL Framework: stable-baselines3 over Ray RLlib

**Decision:** Use stable-baselines3 with PPO algorithm
**Rationale:** 
- stable-baselines3 provides production-ready PPO implementation
- Native Gymnasium support without wrapper complexity
- Better documented for single-agent scenarios
- Lower overhead than Ray for single-machine training

**Alternatives Considered:**
- Ray RLlib: More scalable but heavier, overkill for single-agent
- TF-Agents: Less maintained, fewer Gymnasium integrations
- Custom PPO: Too much implementation overhead, harder to reproduce

### 2. State Space Design: 72-dimensional continuous space

**Decision:** Use Box space with 72 dimensions (14 one-hot + 24 + 24 + 5 + 1 + 1 + 3)
**Rationale:**
- Captures all relevant attack state information
- Compatible with stable-baselines3 MultiInputPolicy
- Normalized to [0,1] for stable learning
- Includes temporal (time_elapsed, remaining_budget) and asset status features

**Alternatives Considered:**
- Discrete state space: Too large (2^72 combinations), sparse rewards
- Partially observable: Would require POMDP, harder to train

### 3. Action Space: Masked Discrete with Dict space

**Decision:** Use Dict space with stage, technique, target, stealth discrete subspaces + action masking
**Rationale:**
- Structured action representation matches attack planning semantics
- Action masking prevents invalid stage transitions
- Compatible with stable-baselines3 MaskableppoPolicy

**Alternatives Considered:**
- Flat discrete: Would require 60,480 actions (14 × 90 × 24 × 2), sparse
- Continuous: Unnatural for discrete attack decisions

### 4. Reward Function: Multi-component with learned weights

**Decision:** Weighted sum: stage_progress (0.3) + success (0.25) + stealth (0.2) + time_penalty (0.15) + detection_penalty (0.1), clipped to [-5, +5]
**Rationale:**
- Multi-objective reward captures attack optimization goals
- Fixed weights chosen based on domain expertise (per методы_v2.md Section 3.2)
- Clipping prevents reward explosion

**Alternatives Considered:**
- Learned reward weights: Too complex for initial implementation
- Sparse only at IMPACT: Too hard to learn, would require HRL

### 5. Risk Prediction: Random Forest over Neural Network

**Decision:** Use Random Forest classifier + regressor
**Rationale:**
- Interpretable feature importance for security analysts
- Handles mixed numerical/categorical features well
- Provides probability estimates with confidence intervals naturally
- Faster training and inference than neural networks

**Alternatives Considered:**
- XGBoost: Slightly better accuracy but less interpretable
- Neural Network: Overkill for tabular data, less interpretable
- Logistic Regression: Too simple for non-linear relationships

### 6. Report Generation: LaTeX with Matplotlib

**Decision:** Generate LaTeX documents rendered to PDF
**Rationale:**
- Publication-ready formatting for scientific papers
- Native support for tables, figures, mathematical notation
- Reproducible through source

**Alternatives Considered:**
- HTML/Plotly: Good for interactive but not publication-ready
- Markdown: Limited table support, not standard for publications

## Risks / Trade-offs

[Risk: RL training may not converge to better than random baseline]
→ Mitigation: Use curriculum learning, start with simple scenarios, implement early stopping

[Risk: Environment state representation may miss critical information]
→ Mitigation: Conduct ablation studies on state features, log state distributions

[Risk: Action masking implementation may have bugs]
→ Mitigation: Extensive testing with invalid action injection

[Risk: Random Forest may overfit to training scenarios]
→ Mitigation: Use cross-validation k=5, hold out test set, monitor generalization

[Risk: Model export compatibility across environments]
→ Mitigation: Export to ONNX format, version model files (rl_attacker_v1.0.zip)

## Migration Plan

1. **Phase 1: Environment Setup** (Day 1)
   - Update requirements.txt with ML dependencies
   - Verify existing tests still pass
   
2. **Phase 2: RL Environment** (Day 2)
   - Implement CyberAttackEnv in src/ml/environment.py
   - Write unit tests for environment

3. **Phase 3: PPO Agent** (Day 3)
   - Implement PPOAttackerAgent wrapper
   - Implement TrainingPipeline with checkpointing

4. **Phase 4: Risk Prediction** (Day 4)
   - Implement RiskPredictor in src/ml/predictor.py
   - Generate training data from simulations

5. **Phase 5: Report Generation** (Day 5)
   - Implement ReportGenerator
   - Create CLI commands in main.py

6. **Phase 6: Integration & Testing** (Day 6)
   - Run comparison: RL vs Adaptive vs Random
   - Verify all 130+ tests pass

## Open Questions

- Should we implement LSTM/GRU for sequential state encoding?
- Should we support multi-agent RL for coordinated attacks?
- Should we implement PPO with curiosity for exploration?
- How to handle scenario-specific reward tuning?
