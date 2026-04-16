## 1. Modify Network Model

- [x] 1.1 Add `Field(default_factory=list)` to `nodes` field in [`src/models/network.py`](src/models/network.py:22)
- [x] 1.2 Add `Field(default_factory=list)` to `edges` field in [`src/models/network.py`](src/models/network.py:23)

## 2. Create Network Resolution Utility

- [x] 2.1 Create new file [`src/config/network_resolver.py`](src/config/network_resolver.py) with `resolve_network(config, default_network_path)` function
- [x] 2.2 Implement logic to check for embedded `network` dict
- [x] 2.3 Implement logic to check for `network` path reference
- [x] 2.4 Implement logic to check for `default_network: true` flag
- [x] 2.5 Raise `ConfigurationError` when no network found

## 3. Update SimulationEngine

- [x] 3.1 Modify [`src/simulator/engine.py`](src/simulator/engine.py) constructor to accept optional `network_data` parameter
- [x] 3.2 Add validation: if `nodes` is empty after resolution, raise `ConfigurationError` with clear message
- [x] 3.3 Import and use `resolve_network()` from network_resolver

## 4. Update Dash App

- [x] 4.1 Modify [`src/visualization/dash_app.py`](src/visualization/dash_app.py:468) to use `resolve_network()` instead of direct `config.get("network", config)`
- [x] 4.2 Update error handling to catch `ConfigurationError` and display user-friendly message

## 5. Update Scenario Configs (Optional)

- [x] 5.1 Add `"default_network": true` to [`configs/scenarios/phishing_campaign.json`](configs/scenarios/phishing_campaign.json)
- [x] 5.2 Add `"default_network": true` to [`configs/scenarios/insider_threat.json`](configs/scenarios/insider_threat.json)

## 6. Testing

- [x] 6.1 Test that `techno_stroy_full.json` still works (embedded nodes/edges)
- [x] 6.2 Test that demo configs with nested `network` still work
- [x] 6.3 Test that `phishing_campaign.json` with `default_network: true` works
- [x] 6.4 Test that `insider_threat.json` with `default_network: true` works
- [x] 6.5 Test error message when no network available

## 7. Fix Dash Reloader Issue

- [x] 7.1 Investigate [`src/visualization/components.py`](src/visualization/components.py) Reloader component
- [x] 7.2 Add retry logic or initial delay for `_reload-hash` endpoint
- [x] 7.3 OR disable reloader in production mode
