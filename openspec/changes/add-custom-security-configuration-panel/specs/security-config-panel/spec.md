## ADDED Requirements

### Requirement: Security Configuration Tab
The system SHALL provide a "Security Configuration" tab in the dashboard UI accessible from the main tabbed interface.

### Requirement: Node Selection
The system SHALL display a dropdown populated with all nodes from the currently loaded network configuration. Selecting a node SHALL make its security parameters editable.

#### Scenario: Populate node selector
- **WHEN** user navigates to Security Configuration tab
- **THEN** node selector dropdown SHALL contain all nodes from current network configuration

#### Scenario: Select a node
- **WHEN** user selects a node from dropdown
- **THEN** security parameter inputs SHALL display current values for that node

### Requirement: Detection Probability Input
The system SHALL provide an input field for Detection Probability with range 0.0-1.0 and step 0.05. The input SHALL accept decimal values and SHALL validate that values are within range.

#### Scenario: Enter valid detection probability
- **WHEN** user enters 0.75 in Detection Probability field
- **THEN** value SHALL be accepted and stored as 0.75

#### Scenario: Enter invalid detection probability
- **WHEN** user enters 1.5 in Detection Probability field
- **THEN** system SHALL reject value and display error message

### Requirement: Exploitation Difficulty Input
The system SHALL provide an input field for Exploitation Difficulty with range 0.0-1.0 and step 0.05. The input SHALL accept decimal values and SHALL validate that values are within range.

#### Scenario: Enter valid exploitation difficulty
- **WHEN** user enters 0.3 in Exploitation Difficulty field
- **THEN** value SHALL be accepted and stored as 0.3

### Requirement: Security Controls Effectiveness Input
The system SHALL provide an input field for Security Controls Effectiveness with range 0.0-1.0 and step 0.05. The input SHALL accept decimal values and SHALL validate that values are within range.

#### Scenario: Enter valid security effectiveness
- **WHEN** user enters 0.6 in Security Controls Effectiveness field
- **THEN** value SHALL be accepted and stored as 0.6

### Requirement: Patch Status Selection
The system SHALL provide a dropdown for Patch Status with options: "not_patched", "partial", "patched". The default value SHALL be "not_patched".

#### Scenario: Select patch status
- **WHEN** user selects "patched" from Patch Status dropdown
- **THEN** value SHALL be stored as "patched"

### Requirement: Apply Configuration to Node
The system SHALL provide an "Apply to Node" button that saves the current parameter values to the selected node's configuration in memory.

#### Scenario: Apply configuration successfully
- **WHEN** user fills in parameters and clicks "Apply to Node" with node selected
- **THEN** configuration SHALL be saved to global state
- **AND** success message SHALL be displayed

#### Scenario: Apply without node selection
- **WHEN** user clicks "Apply to Node" without selecting a node
- **THEN** system SHALL prevent the operation
- **AND** error message SHALL be displayed

### Requirement: Save Configuration
The system SHALL provide a "Save Configuration" button that writes the current global security configuration to a JSON file in the `configs/security/` directory with timestamp in filename.

#### Scenario: Save configuration
- **WHEN** user clicks "Save Configuration"
- **THEN** JSON file SHALL be created at `configs/security/security_config_YYYYMMDD_HHMMSS.json`
- **AND** success message with filename SHALL be displayed

### Requirement: Load Configuration
The system SHALL provide a "Load Configuration" button that loads the most recently saved configuration file from `configs/security/` directory.

#### Scenario: Load configuration successfully
- **WHEN** user clicks "Load Configuration"
- **AND** saved configuration files exist
- **THEN** most recent file SHALL be loaded
- **AND** global state SHALL be updated
- **AND** success message SHALL be displayed

#### Scenario: Load with no saved configurations
- **WHEN** user clicks "Load Configuration"
- **AND** no saved configuration files exist
- **THEN** error message SHALL be displayed indicating no configurations found

### Requirement: Display Current Configuration
The system SHALL display the current in-memory security configuration in a formatted text area for review.

#### Scenario: Display configuration
- **WHEN** Security Configuration tab is active
- **THEN** current configuration SHALL be displayed in JSON format
