## Context

The cyber attack simulator has completed Stages 1-4 with a fully functional CLI-based research prototype:
- 226+ passing tests across all components
- RL agent trained achieving 42.38 mean reward
- All metrics (MTTC, Attack Success Rate, Detection Rate) working
- Scientific results documented in docs/results.md

Current state is CLI-only, limiting practical use for defense demonstrations and stakeholder presentations. Stage 5 transforms the prototype into a production-ready tool with web interface, visualizations, and demo scenarios.

**Constraints:**
- Must maintain backward compatibility with existing simulation engine
- No new heavy dependencies beyond visualization libraries
- Dashboard must load in <3 seconds, animation in <5 seconds
- Must support 100+ concurrent simulation results

**Stakeholders:** Security researchers, penetration testers, CISOs, academic presenters

## Goals / Non-Goals

**Goals:**
- Create interactive Dash dashboard with control panel and metrics visualization
- Implement attack path animation with MITRE ATT&CK stage color-coding
- Build Sankey diagrams for attack flow and detection layer breakdown
- Develop four pre-configured demo scenarios (phishing, APT, insider, ransomware)
- Add CLI commands for dashboard, animate, demo, and export
- Write comprehensive user documentation and demo script
- Achieve 20+ passing tests for visualization components

**Non-Goals:**
- Cloud deployment or multi-user authentication
- Real-time network monitoring integration
- Database persistence layer
- Mobile-responsive design

## Decisions

### 1. Dash over Flask + Custom HTML
**Decision:** Use Dash (Plotly) for the web dashboard
**Rationale:** Dash provides built-in interactivity, reactive callbacks, and Plotly integration for charts without requiring separate frontend development. Alternative considered: Flask + React - would require more code and separate frontend build pipeline.
**Alternative:** Streamlit - simpler but less customizable for complex control panels

### 2. NetworkX for Graph Visualization
**Decision:** Use NetworkX for network topology visualization
**Rationale:** Already available in project ecosystem, provides excellent graph algorithms, integrates well with matplotlib/plotly. Alternative considered: D3.js - would require JavaScript frontend.

### 3. HTML5 Animation over GIF
**Decision:** Generate HTML5 animations (playable/pausable) instead of GIF
**Rationale:** Smaller file sizes, better interactivity, can be embedded in dashboard. Alternative considered: GIF export - simpler but no playback controls.

### 4. Pre-configured Demo Scenarios
**Decision:** Create JSON-based scenario files in configs/scenarios/demo/
**Rationale:** Allows non-technical users to run demonstrations without understanding CLI arguments. Easy to modify and version control.

### 5. MVC Pattern for Dashboard
**Decision:** Separate visualization components (View) from simulation logic (Model) with callbacks (Controller)
**Rationale:** Clean separation allows testing components independently, easier to maintain.

## Risks / Trade-offs

- **[Risk]** Dash callbacks can become slow with large datasets → [Mitigation] Use caching for simulation results, limit to 1000 runs default
- **[Risk]** Browser compatibility for complex visualizations → [Mitigation] Target modern browsers (Chrome, Firefox, Edge), provide static export option
- **[Risk]** Animation file size for long attack paths → [Mitigation] Compress using HTML5, allow frame skipping option
- **[Risk]** Demo scenarios may not reflect real networks → [Mitigation] Document assumptions, allow scenario customization
- **[Trade-off]** Rich interactivity vs. load time → [Mitigation] Lazy loading for heavy components, progress indicators

## Migration Plan

1. **Phase 1 - Core Infrastructure** (Day 1-2)
   - Add visualization dependencies to requirements.txt
   - Create visualization module structure

2. **Phase 2 - Dashboard Development** (Day 3-5)
   - Build Dash app skeleton with layout
   - Implement control panel components
   - Add network graph visualization

3. **Phase 3 - Visualization** (Day 6-8)
   - Implement attack animation system
   - Create Sankey diagram generators
   - Add metrics panel displays

4. **Phase 4 - Demo Scenarios** (Day 9-10)
   - Create four demo scenario JSON files
   - Implement demo runner CLI command

5. **Phase 5 - CLI Integration** (Day 11)
   - Add new commands to main.py
   - Implement export functionality

6. **Phase 6 - Testing & Documentation** (Day 12-13)
   - Write visualization tests
   - Create user guide and demo script

7. **Phase 7 - Final Polish** (Day 14)
   - Performance optimization
   - Bug fixes and edge cases

**Rollback Strategy:** If dashboard causes issues, CLI mode remains fully functional. Simply don't start the dashboard server.

## Open Questions

- Should dashboard support dark/light theme toggle? (Deferred to future enhancement)
- Need to determine optimal default values for demo scenarios based on typical network sizes
- Whether to integrate with tensorboard for training visualization (deferred to Phase 2)