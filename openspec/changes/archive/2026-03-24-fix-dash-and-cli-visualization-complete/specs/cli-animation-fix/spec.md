## ADDED Requirements

### Requirement: CLI animation generates frame-by-frame progression

The CLI animation generator SHALL create HTML animation where each frame shows a different state of network compromise. Frame 1 SHALL show only the initial compromised node in red, and subsequent frames SHALL progressively show additional nodes being compromised as the attack advances through the network.

#### Scenario: Animation with attack path available
- **WHEN** simulation results contain an attack_path with multiple nodes
- **THEN** the animation SHALL generate one frame per attack_path step
- **AND** Frame 1 SHALL show only attack_path[0] as compromised
- **AND** Frame N SHALL show attack_path[0..N] as compromised

#### Scenario: Animation with no attack path
- **WHEN** simulation results contain no attack_path but contain compromised_nodes
- **THEN** the animation SHALL use compromised_nodes to generate frames
- **AND** each frame SHALL show progressive compromise based on node order

#### Scenario: Frame visual differentiation
- **WHEN** comparing Frame 1 to Frame N (where N > 1)
- **THEN** the frames SHALL have visually different node colors
- **AND** Frame 1 SHALL have fewer red nodes than Frame N

### Requirement: Animation file size indicates frame data

The generated animation HTML file SHALL be significantly larger than a static graph file. A static graph without frames is approximately 20KB, while an animated file with frames SHALL be 100KB or larger.

#### Scenario: File size verification
- **WHEN** animation generation completes
- **THEN** the output file SHALL be at least 100KB in size

### Requirement: Animation displays MITRE ATT&CK stage per frame

Each animation frame SHALL display the current MITRE ATT&CK tactic/stage for the attack progression step being visualized.

#### Scenario: MITRE stage display
- **WHEN** a frame is displayed
- **THEN** the frame SHALL show the corresponding MITRE ATT&CK stage name
