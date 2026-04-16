## ADDED Requirements

### Requirement: Consistency Report Structure
The system SHALL generate a DOCUMENTATION_CONSISTENCY_REPORT.md file with sections for: audit date, metric consistency check table, command validation table, issues found table, and recommendations.

### Requirement: Metric Consistency Check Table
The system SHALL include a metric consistency check table comparing AUDIT_REPORT.md, PROJECT_STATUS.md, FINAL_CHECKLIST.md across metrics: Total Tests, Passing Tests, Test Pass Rate, Test Execution Time, Category A Issues, Category B Issues, Category C Issues, Category D Issues, Version, and Status.

### Requirement: Command Validation Table
The system SHALL include a command validation table comparing CLI commands (run, dashboard, animate, demo, export) across USER_GUIDE.md and demo_script.md, verifying actual functionality and consistency.

### Requirement: Issues Found Table
The system SHALL include an issues found table documenting: File name, Issue description, Severity level, and Fix required for each inconsistency detected.

### Requirement: Recommendations Section
The system SHALL include a recommendations section with: immediate fixes needed, future improvements, and list of documentation files requiring updates.

### Requirement: Report Generation During Audit
The system SHALL generate the consistency report during the documentation audit process, capturing the state of all documentation at audit time.

### Requirement: Report Location
The system SHALL place the generated DOCUMENTATION_CONSISTENCY_REPORT.md in the docs/ directory alongside other project documentation.

### Requirement: Metric Value Comparison
The system SHALL compare actual metric values across files and mark each as consistent or inconsistent, showing the specific values found in each file when mismatched.

### Requirement: Severity Classification
The system SHALL classify issues by severity: Critical (broken commands, missing files), High (metric mismatches >10%), Medium (metric mismatches <=10%), Low (formatting/date inconsistencies).

#### Scenario: Report shows all consistent
- **WHEN** documentation audit completes with all metrics consistent
- **THEN** report shows all metrics marked as consistent with green indicators

#### Scenario: Report shows metric mismatches
- **WHEN** documentation audit finds test count of 263 in AUDIT_REPORT.md but 260 in PROJECT_STATUS.md
- **THEN** report shows the mismatch in metric table with actual values from each file

#### Scenario: Report shows broken commands
- **WHEN** documentation audit finds a CLI command that does not work
- **THEN** report lists the command as broken with severity Critical and identifies which file documents it

#### Scenario: Report shows file path issues
- **WHEN** documentation audit finds a file path that does not exist
- **THEN** report lists the broken path with severity Critical and identifies the referencing file

#### Scenario: Report includes actionable recommendations
- **WHEN** documentation audit completes
- **THEN** report includes specific recommendations categorized as immediate fixes, future improvements, and files to update
