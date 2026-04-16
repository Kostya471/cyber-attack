## ADDED Requirements

### Requirement: Cytoscape network graph uses non-deprecated style properties

The Cytoscape network graph stylesheet SHALL use valid, non-deprecated Cytoscape.js properties. The deprecated `label` property used for `width` SHALL be replaced with the correct `node-size` property.

#### Scenario: Node styling uses node-size
- **WHEN** the network graph is rendered in the browser
- **THEN** node styling SHALL use `node-size` for node dimensions
- **AND** SHALL NOT use deprecated `label` for width/height

#### Scenario: Node background and border are explicit
- **WHEN** the network graph is rendered
- **THEN** node styling SHALL include explicit `background-color` property
- **AND** SHALL include explicit `border-width` property

### Requirement: No Cytoscape deprecation warnings in browser console

After the fix, the browser console SHALL NOT display warnings about deprecated Cytoscape style properties.

#### Scenario: Console has no deprecation warnings
- **WHEN** user opens browser DevTools console
- **AND** runs a simulation
- **THEN** there SHALL be no warnings containing "deprecated" related to Cytoscape
- **AND** there SHALL be no warnings about "label" being deprecated for "width"

### Requirement: Edge styling is explicit

The Cytoscape stylesheet SHALL include explicit styling for edges with proper line-color and width properties.

#### Scenario: Edge styling is defined
- **WHEN** the network graph is rendered
- **THEN** edges SHALL have explicit `line-color` property
- **AND** edges SHALL have explicit `width` property
