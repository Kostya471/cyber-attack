## Why

Stage 5 implementation reported as 83% complete (45/54 tasks) with dashboard, animation, Sankey diagrams, and demo scenarios created. However, dependency installation had network issues (PyPI timeouts) and actual runtime functionality was not fully verified. Code may have runtime errors, import issues, configuration problems, or integration bugs that only appear during actual execution.

This stage provides final validation to ensure the cyber attack simulator actually runs, all CLI commands work, the dashboard loads, animations render, and all demo scenarios execute successfully.

## What Changes

- **Environment Validation**: Verify all dependencies are installed and importable (dash, plotly, networkx, pandas), use mirror (pypi.tuna.tsinghua.edu.cn) if PyPI times out
- **CLI Validation**: Test all CLI commands (run, dashboard, animate, demo, export, predict, report, train) with --help and minimal arguments
- **Dashboard Testing**: Start dashboard server, verify UI components load, test Run Simulation and Export Results callbacks
- **Animation Testing**: Generate animation HTML from simulation results and verify it renders correctly
- **Demo Scenario Execution**: Run all 4 demo scenarios (phishing, apt, insider, ransomware) and verify successful completion
- **Full Integration Testing**: Run complete simulation with techno_stroy_full.json and apt.json attacker
- **Bug Fixing**: Fix all critical and high-priority issues found during testing following the fix protocol
- **Documentation**: Create known_issues.md with all unresolved problems categorized by priority (A/B/C/D)
- **Completion Reporting**: Create stage6_completion_report.md with test results, fixes applied, and final status

## Capabilities

### New Capabilities
- `final-validation`: Comprehensive end-to-end testing and validation of all existing capabilities
- `bug-tracking`: Documentation system for categorizing and tracking issues by severity

### Modified Capabilities
- `dash-dashboard`: No requirement changes - validation and bug fixes only
- `attack-animation`: No requirement changes - validation and bug fixes only
- `sankey-diagrams`: No requirement changes - validation and bug fixes only
- `demo-scenarios`: No requirement changes - validation and bug fixes only
- `cli-commands`: No requirement changes - validation and bug fixes only
- `visualization-tests`: No requirement changes - validation and bug fixes only
- `user-documentation`: No requirement changes - validation and bug fixes only

## Impact

**Subsystems Tested**:
- `src/visualization/dash_app.py` - Dashboard application
- `src/visualization/animator.py` - Attack animation generation
- `src/visualization/graphs.py` - Network graph visualization
- `src/main.py` - CLI entry point
- `configs/scenarios/demo/` - Demo scenario configurations
- `src/simulator/engine.py` - Simulation engine
- `src/metrics/security.py` - Security metrics calculation

**Dependencies**:
- dash, plotly, networkx, pandas must be installed and importable

**Error Categories**:
- Category A (Critical): Application crashes - must fix immediately
- Category B (High): Feature does not work as intended - fix before completion
- Category C (Medium): Minor bugs - document if time-constrained
- Category D (Low): Cosmetic issues - document for future improvement
