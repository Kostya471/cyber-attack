## MODIFIED Requirements

### Requirement: RL Comparison Metrics Integration
The security metrics module SHALL include RL comparison metrics.

#### Scenario: RL metric computation
- **WHEN** compute_rl_comparison_metrics(results_rl, results_adaptive, results_random) is called
- **THEN** it SHALL compute: success_rate_comparison, detection_rate_comparison, time_to_impact_comparison
- **AND** return comparison with statistical significance

#### Scenario: Metric aggregation
- **WHEN** aggregating RL results
- **THEN** compute: mean, std, confidence_interval for each metric
- **AND** include p-values for pairwise comparisons

### Requirement: Extended Metrics
The security metrics SHALL extend to include ML-specific indicators.

#### Scenario: ML metric tracking
- **WHEN** tracking ML performance
- **THEN** include: model_inference_time, prediction_confidence, feature_importance

#### Scenario: Risk prediction metrics
- **WHEN** evaluating risk predictor
- **THEN** compute: accuracy, precision, recall, f1_score, roc_auc
- **AND** include confidence intervals for predictions
