## ADDED Requirements

### Requirement: Critical Asset Exposure displays as percentage

The Critical Asset Exposure metric SHALL be displayed as a percentage value (e.g., "0%", "25%") rather than as a raw fraction (e.g., "112/100").

#### Scenario: Zero exposure displays as 0%
- **WHEN** no critical assets have been compromised
- **THEN** the display SHALL show "0%" 
- **AND** SHALL show "No critical assets compromised" as subtitle

#### Scenario: Non-zero exposure displays as percentage
- **WHEN** some critical assets have been compromised
- **THEN** the display SHALL show the exposure rate as "X%"
- **AND** SHALL show the count of compromised assets as subtitle

### Requirement: Critical Asset Exposure subtitle shows asset count

When critical assets have been compromised, the metric display SHALL include a subtitle showing the count of compromised assets.

#### Scenario: Exposure with compromise shows count
- **WHEN** 1 out of 4 critical assets are compromised
- **THEN** the display SHALL show "25%"
- **AND** SHALL show "1 assets compromised" as subtitle

### Requirement: Exposure rate calculation

The exposure percentage SHALL be calculated as (exposure_rate * 100) from the simulation metrics.

#### Scenario: Percentage calculation from exposure rate
- **WHEN** metrics.exposure_rate is 0.25
- **THEN** the display SHALL show "25%"
