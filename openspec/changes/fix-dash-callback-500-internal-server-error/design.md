## Context

The Dashboard starts successfully but clicking "Run Simulation" returns HTTP 500 Internal Server Error. The error occurs when the Dash callback `run_simulation` is triggered via `POST http://127.0.0.1:8050/_dash-update-component`. The callback updates 12 outputs including metrics display, charts, and stores.

Likely causes in order of probability:
1. RL model file not found at expected path (80%)
2. Exception in callback function not being caught (70%)
3. Callback returning wrong number of values (60%)
4. Import error when RL agent is enabled (50%)
5. Simulation engine validation failure (40%)

## Goals / Non-Goals

**Goals:**
- Prevent HTTP 500 errors by catching all exceptions in the callback
- Provide graceful fallback when RL model is unavailable
- Add debug logging for troubleshooting callback issues
- Return user-friendly error messages instead of crashing

**Non-Goals:**
- Not fixing other dashboard issues unrelated to the callback
- Not changing the simulation logic or metrics calculations
- Not modifying the RL agent training pipeline

## Decisions

### Decision 1: Wrap entire callback in try/except

**Choice:** Comprehensive exception handling around all callback logic

**Rationale:** Dash callbacks that raise unhandled exceptions return HTTP 500. Wrapping in try/except catches all exceptions, logs them to terminal, and returns user-friendly error messages using `dash.no_update` for unchanged outputs.

**Alternatives considered:**
- *Per-module try/except*: More granular but more code; not needed since all operations are tightly coupled
- *Rely on Dash's on_error callback*: Only handles some errors; doesn't prevent 500 for unhandled exceptions

### Decision 2: Graceful RL model fallback

**Choice:** If RL model loading fails, disable RL and fall back to adaptive planner

**Rationale:** Users should still be able to run simulations even without the RL model. The callback should not crash if the model file is missing.

**Code pattern:**
```python
if rl_enabled:
    model_path = Path("models/rl_attacker_v1.0.zip")
    if not model_path.exists():
        rl_enabled = False
        progress = "RL model not found, using adaptive planner"
```

### Decision 3: Return exactly 12 values on success, partial on error

**Choice:** On success return all 12 values; on error return error message and `dash.no_update` for others

**Rationale:** Dash requires all Output declarations to receive a value. Using `dash.no_update` preserves existing component state.

## Risks / Trade-offs

[Risk] RL model path is wrong → **Mitigation:** Use `Path(__file__).parent.parent / "models" / "rl_attacker_v1.0.zip"` for absolute path resolution

[Risk] Callback returns wrong number of values → **Mitigation:** Explicitly count 12 outputs in return statement

[Risk] Error messages leak sensitive info → **Mitigation:** Truncate error messages to 100 chars for user display

## Migration Plan

1. Add debug print statements at callback entry
2. Wrap simulation logic in try/except
3. Add RL model existence check before loading
4. Test with RL checkbox unchecked first
5. Test with RL checkbox checked (model present)
6. Test with RL checkbox checked (model missing - should fall back gracefully)

## Open Questions

- Should we add a "debug mode" toggle in the dashboard to enable/disable verbose logging?
