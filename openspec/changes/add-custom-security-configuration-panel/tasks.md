## 1. Dashboard UI - Security Configuration Tab

- [x] 1.1 Add "Security Configuration" tab to main layout in `dash_app.py`
- [x] 1.2 Add node selector dropdown component with empty options list
- [x] 1.3 Add Detection Probability input (number, 0.0-1.0, step 0.05)
- [x] 1.4 Add Exploitation Difficulty input (number, 0.0-1.0, step 0.05)
- [x] 1.5 Add Security Controls Effectiveness input (number, 0.0-1.0, step 0.05)
- [x] 1.6 Add Patch Status dropdown (options: not_patched, partial, patched)
- [x] 1.7 Add "Apply to Node" button
- [x] 1.8 Add "Save Configuration" button
- [x] 1.9 Add "Load Configuration" button
- [x] 1.10 Add status message display area
- [x] 1.11 Add current configuration display (Preformatted JSON view)

## 2. Dashboard Callbacks

- [x] 2.1 Create callback to populate node selector from network config
- [x] 2.2 Create callback to handle "Apply to Node" with validation
- [x] 2.3 Create callback to handle "Save Configuration" (write to configs/security/)
- [x] 2.4 Create callback to handle "Load Configuration" (read most recent file)
- [x] 2.5 Create global NODE_SECURITY_CONFIG state management

## 3. Simulation Engine Integration

- [x] 3.1 Modify `_calculate_exploitation_probability` to accept context parameter
- [x] 3.2 Extract `node_security_config` from context dictionary
- [x] 3.3 Implement custom parameter usage when available
- [x] 3.4 Implement fallback to default values when custom not provided
- [x] 3.5 Apply patch status factor (not_patched=1.0, partial=0.5, patched=0.05)

## 4. Configuration Persistence

- [x] 4.1 Create `configs/security/` directory if not exists
- [x] 4.2 Implement timestamped filename generation (security_config_YYYYMMDD_HHMMSS.json)
- [x] 4.3 Implement JSON serialization for configuration save
- [x] 4.4 Implement JSON deserialization for configuration load
- [x] 4.5 Implement finding most recent file for load operation
