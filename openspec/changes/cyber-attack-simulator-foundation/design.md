## Context

The current simulation framework lacks a modular, probabilistic core and comprehensive data models, limiting realistic attack scenario generation and evaluation of multi‑layer defenses.

## Goals / Non-Goals

**Goals:**
- Provide extensible Pydantic models for infrastructure and attacker profiles.
- Implement a probabilistic core (BetaDistribution, exploitation probability, detection model).
- Deliver a performant Monte Carlo engine capable of 100 runs < 10 seconds.
- Supply a validated JSON configuration schema for a 24‑node network.

**Non-Goals:**
- Full UI or visualization layer (out of scope for foundation).
- Integration with external threat intel feeds (may be added later).

## Decisions

- **Language & Framework:** Python 3.11 with Pydantic v2 for strict typing and validation.
- **Probabilistic Modeling:** Use BetaDistribution to represent uncertainty; parameters derived from CVSS and expert‑defined uncertainty.
- **Detection Architecture:** Five‑layer model (signature, behavioral, network, SIEM, human) combined via weighted complement probability.
- **Simulation Engine:** Monte Carlo approach with configurable seed for reproducibility; parallel execution via `concurrent.futures`.
- **Configuration Format:** JSON schema validated by Pydantic models; example includes 24 nodes, zones, and attacker profile.

## Risks / Trade-offs

- **Complexity vs. Performance:** Rich models may increase memory usage; mitigated by lazy loading and optional fields.
- **Uncertainty Quantification:** Choosing Beta parameters may be subjective; provide defaults and allow overrides.
- **Future Extensibility:** Designing interfaces now to avoid breaking changes later.

## Migration Plan

- Add new modules under `src/` without modifying existing code.
- Update `requirements.txt` with new dependencies.
- Run existing unit tests to ensure no regressions.

## Open Questions

- Exact weighting coefficients for detection layers (to be refined after empirical evaluation).
