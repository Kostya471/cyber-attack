## Context

Network security parameters are currently hardcoded in JSON configuration files. Users must manually edit files to change detection probabilities, exploitation difficulty, or security control effectiveness. This requires technical knowledge and cannot be done during active simulation sessions.

The dashboard is built using Dash (Plotly). The simulation engine in `src/simulator/engine.py` calculates exploitation probabilities based on node vulnerability data and hardcoded defaults.

## Goals / Non-Goals

**Goals:**
- Provide interactive UI for configuring per-node security parameters
- Support real-time configuration changes during simulation sessions
- Enable save/load/export/import of configurations as JSON files
- Integrate custom parameters into simulation engine without breaking existing behavior

**Non-Goals:**
- Replacing the existing JSON configuration file system (dashboard is for interactive use, files remain the source of truth for initial load)
- Modifying vulnerability database or CVSS scoring logic
- Implementing user authentication or multi-user configuration management

## Decisions

### 1. Dashboard Architecture: New Tab vs. Modal

**Decision:** Add a new "Security Configuration" tab to the existing tabbed dashboard layout.

**Rationale:** A dedicated tab provides persistent access and better UX than a modal overlay. Users can switch between views without losing their configuration state. The existing dashboard already uses a tabbed structure, so this maintains consistency.

**Alternatives Considered:**
- Modal overlay: Faster to access but loses state when closed
- Sidebar panel: Takes up screen space permanently

### 2. Configuration Storage: Global State + JSON Files

**Decision:** Store active configuration in module-level global `NODE_SECURITY_CONFIG` dict, persist to `configs/security/` directory as timestamped JSON files.

**Rationale:** Dash callbacks require state storage outside the callback scope. Global state provides fast in-memory access during simulation. JSON files in a dedicated directory provide persistence and allow sharing between sessions.

**Alternatives Considered:**
- Dash Store component: Limited to 2MB, complex for nested data
- Browser localStorage: Not accessible to simulation engine running on server

### 3. Parameter Validation: Client-Side Only

**Decision:** Validate parameter ranges (0.0-1.0) in Dash callbacks before applying.

**Rationale:** Input validation at the UI layer provides immediate feedback. Server-side re-validation occurs in the engine when parameters are actually used in calculations.

**Alternatives Considered:**
- Server-side only validation: Slower user feedback
- Dual validation: Additional complexity for marginal benefit

### 4. Engine Integration: Context Dictionary Injection

**Decision:** Pass custom security config to engine via `context` dictionary parameter in `_calculate_exploitation_probability`.

**Rationale:** Minimal intrusion into existing engine architecture. The engine already accepts a context dict for situational data. Custom config is merged with existing context, defaulting to hardcoded values when not provided.

**Alternatives Considered:**
- Modify node data structures directly: Risk of breaking existing code
- Create separate calculation path: Code duplication

## Risks / Trade-offs

- **Risk:** Global state may be lost on server restart during long-running simulations
  - **Mitigation:** Document that configurations should be saved to JSON periodically; add auto-save callback on parameter changes

- **Risk:** JSON file accumulation in `configs/security/`
  - **Mitigation:** Implement cleanup policy or filename pattern matching for loading (load most recent)

- **Risk:** Parameter changes mid-simulation may cause non-deterministic behavior
  - **Mitigation:** Changes apply to future calculations only; simulation run maintains internal state consistency

- **Trade-off:** More complex testing (UI + engine integration)
  - **Mitigation:** Test callbacks independently; integration tests for engine with mock context
