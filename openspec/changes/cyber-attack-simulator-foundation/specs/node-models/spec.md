## ADDED Requirements

### Requirement: Data Model Definitions
The system SHALL provide comprehensive Pydantic models for infrastructure components, including `Node`, `Edge`, `Network`, and `AttackerProfile`. Each model MUST enforce strict typing and validation of all fields as described in the design document.

#### Scenario: Valid Node Creation
- **WHEN** a developer creates a `Node` instance with all required fields populated correctly
- **THEN** the instance is created without validation errors and all attributes are accessible with correct types.

#### Scenario: Invalid OS Field
- **WHEN** a `Node` is instantiated with an unsupported operating system string
- **THEN** a validation error is raised indicating the OS value is invalid.
