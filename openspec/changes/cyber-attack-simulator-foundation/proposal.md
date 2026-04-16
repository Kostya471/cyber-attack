## Why

The current cyber‑attack simulation tools lack a modular, probabilistic core that can model attacker behavior, multi‑layer detection, and realistic network configurations. This limits the ability of security teams to evaluate defenses against sophisticated, multi‑stage attacks. Introducing a foundation for a next‑generation simulator (v2.0) will provide a flexible, extensible platform for research and operational testing.

## What Changes

- Add detailed Pydantic data models for nodes, edges, networks, and attacker profiles.
- Implement a probabilistic core with BetaDistribution, ExploitationProbabilityCalculator, and MultiLayerDetectionModel.
- Provide a Monte Carlo simulation engine skeleton with performance constraints.
- Introduce JSON configuration schema for a 24‑node network.
- Include validation schemas and documentation.

## Capabilities

### New Capabilities
- `node-models`: Structured representation of infrastructure components, vulnerabilities, and security controls.
- `exploitation-probability`: Calculation of exploit success probabilities using CVSS, attacker skill, patch status, and contextual factors.
- `detection-model`: Multi‑layer detection framework combining signature, behavioral, network, SIEM, and human analysis.
- `simulation-engine`: Monte‑Carlo engine to run large numbers of attack simulations efficiently.
- `config-schema`: JSON schema defining network topology, node attributes, and attacker profiles for a 24‑node scenario.

### Modified Capabilities
- *(none)*

## Impact

- New modules under `src/models/`, `src/simulator/`, and `src/validation/`.
- Updated documentation and design artifacts.
- No breaking changes to existing codebase (new package is additive).
