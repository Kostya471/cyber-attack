## ADDED Requirements

### Requirement: Dashboard animation shall display progressive attack compromise

The system SHALL provide a function `create_dashboard_animation_figure()` that creates a Plotly Figure with animation frames showing nodes turning from green (SAFE) to red (COMPROMISED) as the attack progresses through the network.

#### Scenario: Animation shows progressive compromise
- **WHEN** user runs a simulation and views the dashboard animation
- **THEN** the animation displays frames where nodes progressively turn red as they are compromised in attack order

#### Scenario: Animation returns go.Figure object
- **WHEN** `create_dashboard_animation_figure()` is called
- **THEN** it SHALL return a `plotly.graph_objects.Figure` object (not a file path string)

#### Scenario: Animation is limited to reasonable frame count
- **WHEN** creating animation with more than 15 frames worth of data
- **THEN** the function SHALL limit to max_frames=15 by sampling the attack path

#### Scenario: Nodes are deduplicated in attack path
- **WHEN** building animation frames from attack path
- **THEN** consecutive duplicate nodes SHALL be removed to show unique progression steps

#### Scenario: Animation plays on user interaction
- **WHEN** user clicks the "Play" button in the animation controls
- **THEN** nodes SHALL animate progressively showing the attack spread

### Requirement: Dashboard animation callback shall use Figure object

The `update_animation()` callback in `dash_app.py` SHALL return a `dcc.Graph` component with a `go.Figure` figure property (not a file path string).

#### Scenario: Callback returns Figure for Graph component
- **WHEN** `update_animation()` callback executes successfully
- **THEN** it SHALL return `dcc.Graph(figure=go.Figure, ...)` where figure is a Plotly Figure object

#### Scenario: No Plotly.animate rejection errors
- **WHEN** animation is played in the browser
- **THEN** there SHALL be no "Plotly.animate rejected" errors in the browser console

#### Scenario: All nodes start as SAFE (green)
- **WHEN** Frame 1 of animation is displayed
- **THEN** all nodes SHALL be colored green indicating SAFE state

#### Scenario: Compromised nodes turn red progressively
- **WHEN** Frame N of animation is displayed (where N > 1)
- **THEN** the first N nodes in the attack path SHALL be colored red indicating COMPROMISED state
