# Cyber Attack Simulator - User Guide

**Last Updated:** 2026-03-23

## Overview

The Cyber Attack Simulator provides an interactive dashboard for simulating and visualizing cyber attack scenarios. This guide covers all features and usage patterns.

## Quick Start

### Running a Demo

The fastest way to get started is to run one of the pre-configured demo scenarios:

```bash
# Run the phishing demo
python src/main.py demo -s phishing

# Run the APT demo
python src/main.py demo -s apt

# Run the insider threat demo
python src/main.py demo -s insider

# Run the ransomware demo
python src/main.py demo -s ransomware
```

### Interactive Dashboard

Start the interactive dashboard with:

```bash
python src/main.py dashboard
# or with custom settings
python src/main.py dashboard --port 8080 --host 0.0.0.0 --debug
```

Then open your browser to `http://127.0.0.1:8050`.

## Dashboard Features

### Control Panel

The control panel on the left side allows you to configure simulations:

- **Network Configuration**: Select from available network topologies
- **Attacker Profile**: Choose between novice, expert, APT, or insider profiles
- **Number of Runs**: Adjust from 10 to 1000 simulations
- **Random Seed**: Set for reproducible results
- **Human Factor Toggle**: Enable/disable human behavior modeling
- **RL Agent Toggle**: Use reinforcement learning agent

### Metrics Display

The right panel shows key security metrics after simulation:

- **Mean Time To Compromise (MTTC)**: Average time for attacks to succeed
- **Attack Success Rate**: Percentage of successful attacks
- **Detection Rate**: How often attacks are detected
- **Risk Score**: Overall risk gauge (0-10)
- **Critical Asset Exposure**: Number of critical assets compromised

### Visualizations

- **Network Graph**: Interactive topology visualization with zoom/pan
- **Attack Flow Sankey**: Flow diagram showing MITRE ATT&CK stage progression
- **Detection Layer Sankey**: Breakdown of detection effectiveness

## CLI Commands

### run

Run a custom simulation:

```bash
python src/main.py run \
  --config configs/network/techno_stroy_full.json \
  --attacker configs/attackers/apt.json \
  --n-runs 100 \
  --seed 42
```

### dashboard

Launch the interactive web dashboard:

```bash
python src/main.py dashboard --port 8050
```

Options:
- `--port, -p`: Port number (default: 8050)
- `--host, -H`: Host address (default: 127.0.0.1)
- `--debug, -d`: Enable debug mode

### animate

Generate an attack animation from simulation results:

```bash
python src/main.py animate \
  --scenario configs/scenarios/demo/phishing_demo.json \
  --results results/simulation_results.json \
  --output attack_animation.html \
  --fps 2
```

Options:
- `--scenario, -s`: Path to scenario config
- `--results, -r`: Path to simulation results JSON
- `--output, -o`: Output HTML file path
- `--fps`: Frames per second (default: 2)

### demo

Run a pre-configured demo scenario:

```bash
python src/main.py demo -s phishing --runs 100 --seed 42
```

Options:
- `--scenario, -s`: Demo scenario (phishing, apt, insider, ransomware)
- `--runs, -n`: Number of simulations (default: 100)
- `--seed, -S`: Random seed (default: 42)
- `--no-animation`: Skip animation generation

### export

Export simulation results to different formats:

```bash
python src/main.py export \
  --input results/simulation_results.json \
  --output results/export.csv \
  --format csv
```

### report

Generate a scientific report from results:

```bash
python src/main.py report \
  --input results/simulation_results.json \
  --output docs/results \
  --format pdf
```

## Demo Scenarios

### Phishing Demo
Simulates a phishing campaign targeting user workstations. Demonstrates how initial access through social engineering can lead to broader network compromise.

### APT Demo
Advanced Persistent Threat scenario with sophisticated attacker techniques. Shows multi-stage attacks with lateral movement and data exfiltration.

### Insider Threat Demo
Malicious insider with privileged access. Demonstrates detection challenges with legitimate credential usage.

### Ransomware Demo
Ransomware attack with encryption and lateral spread. Shows the importance of backup systems and quick detection.

## API Usage

### Python API

You can also use the visualization modules programmatically:

```python
from src.visualization.animator import AttackAnimator
from src.visualization.graphs import SankeyGenerator
from src.visualization.dash_app import create_dashboard

# Create animation
animator = AttackAnimator(fps=2, show_stages=True)
animator.create_animation(
    network_data=network_config,
    simulation_results=results,
    output_path="animation.html"
)

# Create Sankey diagrams
sankey_gen = SankeyGenerator()
attack_flow = sankey_gen.create_attack_flow_sankey(results)
detection_flow = sankey_gen.create_detection_layer_sankey(results)

# Create dashboard
app = create_dashboard(port=8050)
app.run_server(debug=True)
```

## Configuration Files

### Network Configuration

Networks are defined in JSON format:

```json
{
  "nodes": [
    {"id": "server1", "zone": "SERVER_SEGMENT", "type": "server", "critical": true},
    {"id": "workstation1", "zone": "USER_SEGMENT", "type": "workstation"}
  ],
  "edges": [
    {"source": "server1", "target": "workstation1"}
  ]
}
```

### Attacker Profiles

Attacker profiles define attacker characteristics:

```json
{
  "name": "APT Attacker",
  "skill_level": 0.9,
  "resources": 0.8,
  "initial_compromise": "web-server",
  "target": "database"
}
```

## Troubleshooting

### Dashboard Won't Start

- Check if port 8050 is already in use
- Try a different port: `python src/main.py dashboard --port 8080`
- Verify all dependencies are installed: `pip install -r requirements.txt`

### Animation Generation Fails

- Ensure you have valid simulation results
- Check that the network config matches the results
- Try reducing the number of results for faster generation

### Tests Fail

- Run tests with: `pytest tests/test_visualization.py -v`
- Check that all visualization dependencies are installed
- Verify no deprecated warnings in test output

## Performance Considerations

- **Dashboard Load Time**: Target is under 3 seconds
- **Animation Render Time**: Target is under 5 seconds
- **Max Simulations**: Recommended up to 1000 runs per dashboard session
- **Large Networks**: Tested with up to 50 nodes

## Getting Help

- Run `python src/main.py --help` for general help
- Run `python src/main.py <command> --help` for command-specific help
- Check the demo scripts in `docs/demo_script.md`
