## ADDED Requirements

### Requirement: AttackAnimator class generates animated visualization
The AttackAnimator class SHALL generate animated attack path visualization showing node compromise over time.

#### Scenario: Animation creation
- **WHEN** AttackAnimator.create_animation() is called with network and results
- **THEN** an animated HTML visualization is generated at specified output path

#### Scenario: Animation output format
- **WHEN** animation is created
- **THEN** output is saved as interactive HTML file

### Requirement: Animation uses MITRE ATT&CK stage color-coding
The animation SHALL color-code nodes by attack stage using the defined color scheme.

#### Scenario: Stage color mapping
- **WHEN** attack progresses through stages
- **THEN** nodes are colored according to: RECONNAISSANCE=#808080, INITIAL_ACCESS=#FFD700, EXECUTION=#FFA500, PERSISTENCE=#FF6347, PRIVILEGE_ESCALATION=#DC143C, LATERAL_MOVEMENT=#9370DB, COLLECTION=#4B0082, EXFILTRATION=#8B0000, IMPACT=#000000

#### Scenario: Stage progression visualization
- **WHEN** animation plays
- **THEN** node colors update to reflect current attack stage

### Animation supports configurable FPS
The animation SHALL support configurable frames per second (default 2 FPS).

#### Scenario: FPS configuration
- **WHEN** create_animation() is called with fps parameter
- **THEN** animation plays at specified frame rate

### Requirement: Animation shows stages toggle
The animation SHALL support showing or hiding stage labels.

#### Scenario: Stage labels toggle
- **WHEN** create_animation() is called with show_stages=True
- **THEN** stage labels display on animation

### Requirement: Animation is playable and pausable
The generated HTML animation SHALL include playback controls.

#### Scenario: Play button
- **WHEN** user clicks play button
- **THEN** animation starts playing

#### Scenario: Pause button
- **WHEN** user clicks pause button
- **THEN** animation stops at current frame

#### Scenario: Export to HTML
- **WHEN** animation completes
- **THEN** HTML file is saved to specified output path