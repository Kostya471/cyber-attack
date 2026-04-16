# Demo Script for Cyber Attack Simulator

**Last Updated:** 2026-03-23

This document provides a structured script for presenting the Cyber Attack Simulator to stakeholders.

## Pre-Demo Checklist

- [ ] Dashboard server can be started
- [ ] All demo scenarios are available
- [ ] Test animation generation
- [ ] Prepare sample results for backup

## Demo Structure

### Introduction (2 minutes)

**Speaker:** "Today I'll demonstrate our Cyber Attack Simulator, a Monte Carlo simulation tool for understanding attack dynamics and evaluating defense strategies."

**Show:** Dashboard overview

**Key Points:**
- Monte Carlo simulation with statistical rigor
- MITRE ATT&CK framework alignment
- Interactive visualizations for stakeholders

---

### Demo 1: Phishing Campaign (5 minutes)

**Command:**
```bash
python src/main.py demo -s phishing --runs 100
```

**Talking Points:**
1. "Let's start with a phishing campaign targeting our user workstations"
2. "We run 100 simulations to get statistically meaningful results"
3. "Notice the attack flow Sankey - shows how attacks progress through MITRE ATT&CK stages"

**Demonstrate:**
1. Show the attack flow diagram
2. Point out the most common attack paths
3. Highlight detection points

**Questions to Anticipate:**
- "Why do some attacks succeed?"
- "How does human factor affect outcomes?"

---

### Demo 2: Interactive Dashboard (5 minutes)

**Command:**
```bash
python src/main.py dashboard
```
Then open http://127.0.0.1:8050

**Talking Points:**
1. "The dashboard provides an interactive way to explore scenarios"
2. "We can adjust parameters and see results in real-time"

**Demonstrate:**
1. Change attacker profile from novice to expert
2. Increase number of runs
3. Enable/disable human factor
4. Run simulation and show metrics

**Key Metrics to Highlight:**
- Mean Time to Compromise (MTTC)
- Attack Success Rate
- Detection Rate
- Risk Score gauge

---

### Demo 3: APT Scenario (5 minutes)

**Command:**
```bash
python src/main.py demo -s apt --runs 200
```

**Talking Points:**
1. "APT attacks are more sophisticated and harder to detect"
2. "Notice the longer attack paths and more stages"
3. "The RL agent helps model intelligent adversaries"

**Demonstrate:**
1. Show the longer attack paths
2. Compare success rates between novice and APT
3. Show how detection rate changes

---

### Demo 4: Insider Threat (5 minutes)

**Command:**
```bash
python src/main.py demo -s insider --runs 100
```

**Talking Points:**
1. "Insider threats are particularly challenging"
2. "The attacker already has legitimate access"
3. "Detection relies on behavioral anomalies"

**Demonstrate:**
1. Show insider attack patterns
2. Highlight the difficulty in detection
3. Discuss mitigation strategies

---

### Demo 5: Ransomware Spread (5 minutes)

**Command:**
```bash
python src/main.py demo -s ransomware --runs 100
```

**Talking Points:**
1. "Ransomware demonstrates lateral movement"
2. "Shows importance of backup systems"
3. "Risk score helps prioritize defenses"

**Demonstrate:**
1. Show lateral movement patterns
2. Highlight critical asset exposure
3. Discuss containment strategies

---

### Technical Deep-Dive (3 minutes)

**Commands:**
```bash
# Run with custom configuration
python src/main.py run \
  --config configs/network/techno_stroy_full.json \
  --attacker configs/attackers/apt.json \
  --n-runs 500 --seed 42

# Generate animation
python src/main.py animate \
  --scenario configs/scenarios/demo/apt_demo.json \
  --results results/simulation_results.json \
  --output apt_animation.html
```

**Talking Points:**
1. "CLI mode for automation and CI/CD integration"
2. "Animation helps communicate attack scenarios"
3. "Custom configurations for specific networks"

---

### Q&A (5-10 minutes)

**Common Questions:**

1. **"How accurate are the simulations?"**
   - Based on MITRE ATT&CK framework
   - Validated against published research
   - Statistical confidence intervals provided

2. **"Can we customize scenarios?"**
   - Yes, JSON configuration files
   - Custom network topologies
   - Custom attacker profiles

3. **"What's the computational cost?"**
   - 1000 simulations in under 1 minute
   - Dashboard loads in under 3 seconds
   - Scales to 100+ concurrent simulations

4. **"How do we integrate with existing tools?"**
   - CLI for automation
   - JSON export for data analysis
   - REST API possible for future

---

## Closing Statement

"Thank you for your attention. The simulator is available for you to explore. Key takeaways:

1. Attack simulations provide statistical insight into security posture
2. Interactive visualizations help communicate risks to stakeholders
3. The tool supports both quick demos and deep technical analysis

For more information, see docs/user_guide.md or run `python src/main.py --help`."

---

## Backup Plans

### If Dashboard Fails to Start
- Fall back to CLI demo
- Show pre-generated results in docs/results.md

### If Animations Are Slow
- Reduce number of runs
- Show static screenshots instead
- Use pre-generated animations

### If There Are Technical Issues
- Have slide deck ready as backup
- Show code examples from user_guide.md
- Offer to continue demo after session

---

## Post-Demo Follow-up

After the demo, consider sharing:

1. This demo script document
2. docs/user_guide.md
3. Sample configurations from configs/scenarios/demo/
4. Links to docs/results.md for historical data
