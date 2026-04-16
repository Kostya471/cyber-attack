## Context

Stage 5 created visualization components (dashboard, animations, Sankey diagrams) and demo scenarios, but runtime verification was incomplete due to PyPI network timeouts. This stage provides systematic end-to-end validation to ensure all components actually work.

**Current State**: Code exists at approximately 83% completion (45/54 tasks). Components were implemented but not fully tested in runtime.

**Constraints**:
- Must use mirror (pypi.tuna.tsinghua.edu.cn) if PyPI times out
- Must fix source code, NOT disable or modify tests
- All errors must be logged, not suppressed
- Cannot complete if critical bugs remain undocumented

**Stakeholders**: Developers testing the simulator, demo users, security analysts

## Goals / Non-Goals

**Goals:**
- Verify all dependencies are installed and importable
- Ensure CLI commands are functional with --help and basic execution
- Confirm dashboard starts and main page loads
- Validate at least one complete simulation runs end-to-end
- Verify animation HTML is generated and viewable
- Execute all 4 demo scenarios without crashes
- Fix all Category A (critical) bugs immediately
- Fix all Category B (high) bugs before completion
- Document all Category C and D issues in known_issues.md

**Non-Goals:**
- Perfect code - honesty about limitations is mandatory
- Fixing cosmetic issues (Category D) if time-constrained
- Performance optimization beyond basic functionality
- Refactoring for code cleanliness

## Decisions

### 1. Validation Order: Environment → CLI → Component → Integration

**Decision**: Follow this validation sequence to quickly isolate issues.
**Rationale**: Dependency issues break everything; CLI issues break dashboard and animation; integration testing confirms end-to-end work.
**Alternatives**: Starting with UI testing first would lead to confusing error cascades.

### 2. Mirror for PyPI: pypi.tuna.tsinghua.edu.cn

**Decision**: Use Chinese mirror for pip installations if PyPI times out.
**Rationale**: Stage 5 reported PyPI timeouts; mirror is reliable and fast for Python packages.
**Alternatives**: Attempt retries with extended timeout (tried in stage 5, failed); use alternative mirrors.

### 3. Bug Fixing Priority: A → B → C → D

**Decision**: Fix errors in severity order, stop when time or critical bugs exhausted.
**Rationale**: Category A crashes make the app unusable; Category B breaks key features; Categories C/D are acceptable to defer.
**Alternatives**: Fix by module (may miss critical cross-cutting issues); fix randomly (inefficient).

### 4. Known Issues Documentation Format

**Decision**: Use structured markdown table with ID, description, file, status, and notes.
**Rationale**: Clear categorization enables tracking and future fixes; structured format supports tooling.
**Alternatives**: Unstructured prose (harder to track); database/tracker (overkill for this stage).

## Risks / Trade-offs

[Risk] Dashboard may not start due to missing callbacks or layout errors → Mitigation: Check dash_app.py for callback registration order and layout completeness before running

[Risk] Animation generation may fail if simulation results format changed → Mitigation: Verify simulation output schema matches animator.py input expectations

[Risk] Demo scenarios may have invalid JSON or missing resources → Mitigation: Validate JSON syntax before running; check file paths in configs/scenarios/demo/

[Risk] Network timeout during dependency installation → Mitigation: Already using mirror; if still fails, manually install critical packages first

[Risk] Time may be exhausted fixing Category A issues before reaching Category B → Mitigation: Track timebox per validation step; document remaining issues instead of endless fixing

## Migration Plan

This is a validation/bug-fix stage with no deployment migration. Steps are:
1. Install dependencies (15 min)
2. Run validation tests sequentially (150 min total)
3. Fix critical/high issues found (60 min)
4. Document known issues (30 min)
5. Create completion report (20 min)

Total estimated: ~4.5 hours

## Open Questions

1. Should we test dashboard interactivity (button clicks, dropdowns) programmatically or manually?
2. What constitutes "successful" demo scenario completion - exit code 0 only, or output validation too?
3. Should we create automated test scripts that can be re-run, or manual checklist?
4. If we find Category A issues, should we abort remaining validations to focus on fixes?
