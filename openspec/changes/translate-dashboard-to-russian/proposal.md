## Why

The dashboard is currently only available in English, limiting its accessibility for Russian-speaking stakeholders. Translating all user-facing UI text to Russian will make the tool more accessible and user-friendly for the target audience while keeping technical terms in English for clarity and industry compatibility.

## What Changes

- Translate all user-facing text labels in the dashboard control panel to Russian
- Translate all metrics panel labels and headers to Russian
- Translate progress messages, button text, and error messages to Russian
- Translate visualization titles and graph labels to Russian
- Keep all technical terms (MITRE stages, CVE IDs, hostnames, function names, file paths) in English
- Do not modify component IDs or callback references

## Capabilities

### New Capabilities
- `dashboard-russian-localization`: Localization capability for translating dashboard UI text to Russian while preserving technical terminology

### Modified Capabilities
- `dash-dashboard`: Translate existing UI text (no functional changes, only labels)
- `attack-animation`: Translate animation titles and status text
- `sankey-diagrams`: Translate Sankey diagram titles and labels

## Impact

**Files Modified:**
- `src/visualization/components.py` - Control panel, metrics panel, header labels
- `src/visualization/dash_app.py` - Progress messages, button text, error messages
- `src/visualization/animator.py` - Animation titles, status text
- `src/visualization/graphs.py` - Sankey titles, labels

**Dependencies:**
- No new dependencies required
- No changes to API contracts
- No changes to simulation logic
