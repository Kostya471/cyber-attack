## ADDED Requirements

### Requirement: Network configuration selection in dashboard
The dashboard SHALL load and display the network topology corresponding to the selected scenario configuration instead of a default network.

#### Scenario: TechnoStroy Full network displays 24 nodes
- **WHEN** user selects "TechnoStroy Full" scenario from dropdown
- **THEN** network graph displays 24 nodes including gateway, dmz-*, ws-user-*, database-*, ad-*, app-*, file-* nodes

#### Scenario: Phishing Campaign network displays 12 nodes
- **WHEN** user selects "Phishing Campaign" scenario from dropdown
- **THEN** network graph displays 12 nodes including internet, fw-*, mail-server, web-server, dc, file-server, db-server, ws-admin, ws-user* nodes

#### Scenario: Insider Threat network displays 11 nodes
- **WHEN** user selects "Insider Threat" scenario from dropdown
- **THEN** network graph displays 11 nodes including internet, fw-*, web-server, dc, file-server, db-server, app-server, ws-insider, ws-colleague* nodes

### Requirement: create_network_graph accepts network_config parameter
The `create_network_graph()` function in `dash_app.py` SHALL accept a `network_config` parameter to load the specified network configuration JSON file.

#### Scenario: Valid network config loads successfully
- **WHEN** `create_network_graph(network_config="techno_stroy_full")` is called
- **THEN** function loads `configs/network/techno_stroy_full.json` and returns corresponding network graph data

#### Scenario: Fallback to default on invalid config
- **WHEN** `create_network_graph(network_config="invalid_config")` is called
- **THEN** function logs a warning and returns default network graph

### Requirement: Network graph updates on configuration change
The dashboard network visualization SHALL update immediately when the user changes the scenario dropdown selection.

#### Scenario: Dropdown change triggers graph update
- **WHEN** user changes scenario dropdown from "TechnoStroy Full" to "Phishing Campaign"
- **THEN** network graph, animation, and Sankey diagram all update to reflect the new configuration