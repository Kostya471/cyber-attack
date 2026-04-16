## Context

The project has accumulated 9 documentation files created at different times with varying metrics, dates, and statuses. This includes AUDIT_REPORT.md, PROJECT_STATUS.md, FINAL_CHECKLIST.md, USER_GUIDE.md, known_issues.md, demo_script.md, results.md, stage6_completion_report.md, and README.md. The inconsistency problem spans:
- Test counts (263 total, 258 passing expected)
- Issue counts (A:0, B:1, C:3, D:2 expected)
- Version numbers (v2.0 expected)
- Dates (should be current audit date 2026-03-23)
- CLI commands and file paths that may not exist

**Stakeholders**: Developers, end users, project reviewers who rely on documentation accuracy.

**Constraints**: Must not break existing functionality, must maintain backward compatibility of documentation structure, must complete before deployment/publication.

## Goals / Non-Goals

**Goals:**
- Validate and standardize all metrics across 9 documentation files
- Ensure all CLI commands in documentation actually work when executed
- Verify all file paths referenced in documentation exist
- Create DOCUMENTATION_CONSISTENCY_REPORT.md documenting all findings
- Create DOCUMENTATION_MAINTENANCE_GUIDE.md for future maintenance
- Fix all identified inconsistencies

**Non-Goals:**
- Not restructuring the documentation architecture
- Not adding new features to the codebase
- Not modifying source code based on documentation findings
- Not creating automated CI/CD for documentation (manual process documented)

## Decisions

### Decision 1: Source of Truth Hierarchy

**Choice**: Establish AUDIT_REPORT.md as the primary source of truth for metrics.

**Rationale**: AUDIT_REPORT.md contains the most comprehensive audit data and is already structured for metric reporting. Other files should synchronize to it, not vice versa.

**Alternatives Considered**:
- Use actual test runs as source of truth each time (rejected - too time-consuming for routine updates)
- Use PROJECT_STATUS.md as source (rejected - AUDIT_REPORT has more detail)

### Decision 2: Documentation Update Sequence

**Choice**: Update documentation in specific order: AUDIT_REPORT.md → PROJECT_STATUS.md → FINAL_CHECKLIST.md → known_issues.md → other docs.

**Rationale**: Ensures primary audit data is finalized first, then statistics summary, then completion status, then issue tracking. Each step builds on the previous.

### Decision 3: Metric Validation Approach

**Choice**: Create consistency report as a new file rather than modifying existing files in place.

**Rationale**: Documents the "before" state for traceability, provides evidence of thoroughness, and creates reusable pattern for future audits.

### Decision 4: New Files to Create

**Choice**: Create DOCUMENTATION_MAINTENANCE_GUIDE.md and DOCUMENTATION_CONSISTENCY_REPORT.md in docs/ directory.

**Rationale**: These serve different purposes:
- DOCUMENTATION_MAINTENANCE_GUIDE.md: Proactive guidance for future updates
- DOCUMENTATION_CONSISTENCY_REPORT.md: Reactive report of current audit findings

## Risks / Trade-offs

| Risk | Impact | Mitigation |
|------|--------|------------|
| Incomplete command validation | Commands documented as working may fail | Manually test each command; do not rely on documentation alone |
| Metric drift after update | New commits change metrics before deployment | Freeze documentation state at commit; document any changes |
| False consistency | Files match but are all wrong | Cross-check with actual test runs during implementation |
| Maintenance burden | Guide not followed, inconsistencies recur | Make guide concise and integrate into project workflow |

## Open Questions

1. Should DOCUMENTATION_CONSISTENCY_REPORT.md be regenerated on each project change or kept as historical record?
2. Should we create a git pre-commit hook to warn about documentation inconsistencies?
3. Should the maintenance guide include automated validation scripts?
