## ADDED Requirements

### Requirement: Multi‑Layer Detection Model
The system SHALL implement a `MultiLayerDetectionModel` consisting of five detection layers (signature, behavioral, network, SIEM, human). The model SHALL combine layer probabilities using weighted complement calculation to produce an overall detection probability.

#### Scenario: All Layers Detect
- **WHEN** each detection layer reports a detection (probability 1.0)
- **THEN** the combined detection probability shall be 1.0.

#### Scenario: No Layers Detect
- **WHEN** all detection layers report no detection (probability 0.0)
- **THEN** the combined detection probability shall be 0.0.
