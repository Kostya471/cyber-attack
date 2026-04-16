## ADDED Requirements

### Requirement: Documentation Metric Consistency Validation
The system SHALL validate that all documentation files contain consistent metrics including test counts, issue counts, version numbers, and dates.

### Requirement: Cross-File Metric Extraction
The system SHALL extract and compare metrics across all 9 documentation files: AUDIT_REPORT.md, PROJECT_STATUS.md, FINAL_CHECKLIST.md, USER_GUIDE.md, known_issues.md, demo_script.md, results.md, stage6_completion_report.md, and README.md.

### Requirement: Test Count Validation
The system SHALL verify that all documentation files report the same test counts (263 total, 258 passing, 98.1% pass rate).

### Requirement: Issue Count Validation
The system SHALL verify that all documentation files report the same issue counts (Category A: 0, Category B: 1, Category C: 3, Category D: 2).

### Requirement: Version Consistency Validation
The system SHALL verify that all documentation files report version v2.0.

### Requirement: Date Consistency Validation
The system SHALL verify that all documentation files use current audit date (2026-03-23) or clearly mark historical dates.

### Requirement: CLI Command Validation
The system SHALL validate that all CLI commands documented in USER_GUIDE.md and demo_script.md execute successfully against the actual codebase.

### Requirement: File Path Validation
The system SHALL verify that all file paths referenced in documentation exist and are correct.

### Requirement: Command Execution Testing
The system SHALL test each documented CLI command (run, dashboard, animate, demo, export) to verify it works as documented.

### Requirement: Consistency Report Generation
The system SHALL generate a DOCUMENTATION_CONSISTENCY_REPORT.md file documenting all metrics, their consistency status, any inconsistencies found, and recommendations.

### Requirement: Source of Truth Identification
The system SHALL establish AUDIT_REPORT.md as the primary source of truth for metrics, with other files expected to synchronize to it.

#### Scenario: All metrics consistent across files
- **WHEN** documentation audit is performed
- **THEN** system reports all metrics as consistent when test counts (263/258), issue counts (A:0, B:1, C:3, D:2), version (v2.0), and dates match across all files

#### Scenario: Test count mismatch detected
- **WHEN** documentation audit finds different test counts in different files
- **THEN** system flags the inconsistency and reports which files have mismatched values

#### Scenario: CLI command validation failure
- **WHEN** a documented CLI command fails to execute
- **THEN** system reports the command as broken and identifies which documentation file references it

#### Scenario: File path does not exist
- **WHEN** a file path in documentation does not exist on filesystem
- **THEN** system flags the broken path and identifies the referencing documentation file

#### Scenario: All CLI commands work
- **WHEN** all documented CLI commands are tested
- **THEN** system reports all commands as functional and working as documented
