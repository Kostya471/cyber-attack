## 1. Analysis

- [x] 1.1 Locate all callbacks with `Output('run-simulation-button', 'children')` in `src/visualization/dash_app.py`
- [x] 1.2 Identify which callbacks are conflicting (count should be 1, currently ≥2)
- [x] 1.3 Review the current callback signatures to understand input triggers

## 2. Implementation

- [x] 2.1 Combine duplicate callbacks into single callback function
- [x] 2.2 Use `dash.callback_context` to determine which input triggered the callback
- [x] 2.3 Return appropriate button state based on trigger (Running.../Reset/Stop)
- [x] 2.4 Ensure `prevent_initial_call=True` is set

## 3. Testing

- [x] 3.1 Start dashboard with `python src/main.py dashboard --debug`
- [x] 3.2 Open browser to http://127.0.0.1:8050
- [x] 3.3 Click "Run Simulation" button and verify no console errors
- [x] 3.4 Click "Reset" button and verify button state updates correctly
- [x] 3.5 Verify graphs and metrics update after simulation
