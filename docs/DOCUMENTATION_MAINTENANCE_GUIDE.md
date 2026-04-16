# Documentation Maintenance Guide

**Version:** 1.0  
**Last Updated:** 2026-03-23  
**Purpose:** Guidelines for maintaining documentation consistency

---

## 1. Overview

This guide establishes procedures for maintaining documentation consistency across the Cyber Attack Simulator project. Following these guidelines will prevent metric drift, outdated references, and conflicting information.

## 2. Update Schedule

### Sprint Updates (Every Sprint)
- Review PROJECT_STATUS.md for accuracy
- Update test counts if tests were added/removed
- Verify demo scenarios still work

### Release Updates (Before Each Release)
- Update version numbers in all documentation
- Run full test suite and update metrics
- Verify all CLI commands still work
- Update AUDIT_REPORT.md with final metrics

### Demo Updates (Before Each Demo)
- Verify demo scripts work with current codebase
- Update expected output values
- Test on clean environment

## 3. Source of Truth Hierarchy

When metrics conflict, use this hierarchy:

1. **AUDIT_REPORT.md** - Primary source for audit metrics, test counts, issue counts
2. **PROJECT_STATUS.md** - Summary of project status, syncs with AUDIT_REPORT
3. **FINAL_CHECKLIST.md** - Verification checklist, syncs with AUDIT_REPORT
4. **USER_GUIDE.md** - User-facing documentation, commands should match actual CLI
5. **Other docs** - Reference documentation, should sync with above

## 4. Quick Update Checklist

When updating documentation, verify:

- [ ] Version number updated in all files
- [ ] Test counts match actual test suite
- [ ] Issue counts reflect current known_issues.md
- [ ] Dates are current
- [ ] CLI commands match actual implementation
- [ ] File paths exist in codebase
- [ ] Performance metrics are realistic

## 5. Common Inconsistencies to Watch

### Test Count Drift
**Problem:** Adding/removing tests without updating all docs  
**Solution:** After any test change, update AUDIT_REPORT.md, PROJECT_STATUS.md, FINAL_CHECKLIST.md

### Version Mismatch  
**Problem:** Version updated in some files but not others  
**Solution:** Use search to find all version references before updating

### Stale Issue Counts
**Problem:** known_issues.md shows old counts  
**Solution:** Keep known_issues.md as "current state" - AUDIT_REPORT.md shows "found during audit"

### Broken File Paths
**Problem:** Documentation references files that moved  
**Solution:** Before any file move, search docs for references

### Command Drift
**Problem:** CLI changes but documentation doesn't  
**Solution:** Run `python src/main.py --help` before updating user-facing docs

## 6. Update Procedure Sequence

### When Adding New Features

1. Update USER_GUIDE.md with new commands/options
2. Update demo_script.md if demo scenarios affected
3. Add to PROJECT_STATUS.md if significant feature
4. Update AUDIT_REPORT.md if audit is in progress

### When Fixing Bugs

1. Update known_issues.md with fix details
2. Update AUDIT_REPORT.md issue counts if audit in progress
3. Update PROJECT_STATUS.md if issue was blocking

### When Updating Metrics

1. Always update AUDIT_REPORT.md first
2. Then update PROJECT_STATUS.md to match
3. Then update FINAL_CHECKLIST.md
4. Search for any hardcoded values elsewhere

## 7. Version Control Practices

### Commit Messages for Docs
```
docs: Update test counts to 265 total
docs: Add v2.1 version to all files
docs: Fix broken path references
```

### Branch Strategy
- `main` - Production documentation
- `docs-update-*` - Feature-specific documentation updates
- `audit-*` - Audit-related documentation changes

### Review Requirements
- Documentation changes require review for accuracy
- Metric changes require verification against actual data
- Command changes require testing

## 8. Examples of Proper Documentation Updates

### Example 1: Updating Test Count

```markdown
// Before (AUDIT_REPORT.md)
| Total Tests | 263 |

// After running tests
| Total Tests | 265 |
```

Then sync to PROJECT_STATUS.md:
```markdown
// Before
| Total Tests | 263 |

// After
| Total Tests | 265 |
```

### Example 2: Adding New CLI Command

1. Add to USER_GUIDE.md with syntax and examples
2. Add to demo_script.md if relevant to demos
3. Add to PROJECT_STATUS.md CLI table
4. Add to AUDIT_REPORT.md CLI verification section

### Example 3: Version Bump

1. Search all docs for version number
2. Update AUDIT_REPORT.md first
3. Update PROJECT_STATUS.md
4. Update README.md
5. Update any other references

## 9. Automated Validation (Future)

Planned automated checks:
- Pre-commit hook to warn about version mismatches
- CI check to verify test counts match
- Path existence verification script

## 10. Contact

For questions about documentation standards, refer to:
- AUDIT_REPORT.md for current project status
- PROJECT_STATUS.md for summary
- known_issues.md for current issues

---

*This guide is part of the OpenSpec Documentation Consistency initiative.*
