"""
Tests for visualization module components.

This module provides tests for:
- Dashboard components
- Attack animation
- Sankey diagrams
- CLI commands integration
"""

import json
import tempfile
from pathlib import Path
from typing import Any, Dict, List
from unittest.mock import MagicMock, patch

import pytest

# Test data fixtures


@pytest.fixture
def sample_network_data() -> Dict[str, Any]:
    """Sample network configuration for testing."""
    return {
        "nodes": [
            {"id": "internet", "zone": "INTERNET", "type": "external"},
            {"id": "fw-dmz", "zone": "DMZ", "type": "firewall"},
            {"id": "web-server", "zone": "DMZ", "type": "server"},
            {"id": "fw-internal", "zone": "SERVER_SEGMENT", "type": "firewall"},
            {"id": "dc", "zone": "SERVER_SEGMENT", "type": "domain_controller"},
            {"id": "ws-user", "zone": "USER_SEGMENT", "type": "workstation"},
        ],
        "edges": [
            {"source": "internet", "target": "fw-dmz"},
            {"source": "fw-dmz", "target": "web-server"},
            {"source": "web-server", "target": "fw-internal"},
            {"source": "fw-internal", "target": "dc"},
            {"source": "dc", "target": "ws-user"},
        ],
    }


@pytest.fixture
def sample_simulation_results() -> List[Dict[str, Any]]:
    """Sample simulation results for testing."""
    return [
        {
            "run_id": 1,
            "success": True,
            "time_to_compromise": 100.5,
            "time_to_detect": 80.0,
            "attack_path": [
                "RECONNAISSANCE",
                "INITIAL_ACCESS",
                "EXECUTION",
                "PERSISTENCE",
                "PRIVILEGE_ESCALATION",
                "IMPACT",
            ],
            "compromised_nodes": ["internet", "fw-dmz", "web-server", "dc"],
            "detected": True,
        },
        {
            "run_id": 2,
            "success": False,
            "time_to_compromise": 150.0,
            "time_to_detect": 120.0,
            "attack_path": [
                "RECONNAISSANCE",
                "INITIAL_ACCESS",
                "EXECUTION",
            ],
            "compromised_nodes": ["internet", "fw-dmz"],
            "detected": True,
        },
        {
            "run_id": 3,
            "success": True,
            "time_to_compromise": 90.0,
            "time_to_detect": None,
            "attack_path": [
                "RECONNAISSANCE",
                "INITIAL_ACCESS",
                "EXECUTION",
                "PERSISTENCE",
                "IMPACT",
            ],
            "compromised_nodes": ["internet", "fw-dmz", "web-server"],
            "detected": False,
        },
    ]


# Dashboard Component Tests


class TestDashboardComponents:
    """Tests for dashboard UI components."""

    def test_create_control_panel(self):
        """Test control panel creation."""
        from src.visualization.components import create_control_panel

        panel = create_control_panel()

        assert panel is not None
        assert panel.id == "control-panel"
        assert "Simulation Controls" in str(list(p.children for p in panel.children))

    def test_create_metrics_panel(self):
        """Test metrics panel creation."""
        from src.visualization.components import create_metrics_panel

        panel = create_metrics_panel()

        assert panel is not None
        assert panel.id == "metrics-panel"

    def test_create_header(self):
        """Test header creation."""
        from src.visualization.components import create_header

        header = create_header()

        assert header is not None
        assert "Cyber Attack Simulator Dashboard" in str(header.children)

    def test_create_network_graph(self, sample_network_data):
        """Test network graph creation."""
        from src.visualization.components import create_network_graph

        graph = create_network_graph(sample_network_data)

        assert graph is not None
        assert graph.id == "network-graph"
        assert graph.figure is not None
        assert len(graph.figure.data) > 0

    def test_create_network_graph_default(self):
        """Test network graph with default data."""
        from src.visualization.components import create_network_graph

        graph = create_network_graph()

        assert graph is not None
        assert graph.figure is not None

    def test_create_risk_score_gauge(self):
        """Test risk score gauge creation."""
        from src.visualization.components import create_risk_score_gauge

        fig = create_risk_score_gauge(5.0)

        assert fig is not None
        assert len(fig.data) == 1

    def test_create_risk_score_gauge_low(self):
        """Test risk score gauge with low value."""
        from src.visualization.components import create_risk_score_gauge

        fig = create_risk_score_gauge(2.0)

        assert fig is not None
        # Should be in green zone

    def test_create_risk_score_gauge_high(self):
        """Test risk score gauge with high value."""
        from src.visualization.components import create_risk_score_gauge

        fig = create_risk_score_gauge(8.0)

        assert fig is not None
        # Should be in red zone

    def test_format_metric_value(self):
        """Test metric value formatting."""
        from src.visualization.components import format_metric_value

        result = format_metric_value(123.456, "%", 1)
        assert result == "123.5%"

        result = format_metric_value(100.0, "s", 2)
        assert result == "100.00s"

    def test_format_metric_value_none(self):
        """Test metric value formatting with None."""
        from src.visualization.components import format_metric_value

        result = format_metric_value(None)
        assert result == "N/A"

    def test_format_confidence_interval(self):
        """Test confidence interval formatting."""
        from src.visualization.components import format_confidence_interval

        result = format_confidence_interval(100.0, 90.0, 110.0, "s")
        assert "100.00s" in result
        assert "90.00" in result
        assert "110.00" in result


# Animation Tests


class TestAttackAnimator:
    """Tests for attack animation generator."""

    def test_animator_initialization(self):
        """Test animator initialization."""
        from src.visualization.animator import AttackAnimator

        animator = AttackAnimator(fps=2, show_stages=True)

        assert animator.fps == 2
        assert animator.show_stages is True
        assert animator.figsize == (800, 600)

    def test_build_network_graph(self, sample_network_data):
        """Test network graph building."""
        from src.visualization.animator import AttackAnimator

        animator = AttackAnimator()
        G = animator._build_network_graph(sample_network_data)

        assert len(G.nodes()) == 6
        assert len(G.edges()) == 5

    def test_get_node_colors(self, sample_network_data):
        """Test node color assignment."""
        from src.visualization.animator import AttackAnimator

        animator = AttackAnimator()
        G = animator._build_network_graph(sample_network_data)

        colors = animator._get_node_colors(G, set())

        assert len(colors) == 6
        assert colors["internet"] == animator.zone_colors["INTERNET"]

    def test_get_node_colors_compromised(self, sample_network_data):
        """Test node color assignment with compromised nodes."""
        from src.visualization.animator import AttackAnimator

        animator = AttackAnimator()
        G = animator._build_network_graph(sample_network_data)

        colors = animator._get_node_colors(G, {"internet", "fw-dmz"})

        assert colors["internet"] == animator.state_colors["compromised"]
        assert colors["dc"] == animator.zone_colors["SERVER_SEGMENT"]

    def test_create_static_snapshot(self, sample_network_data, tmp_path):
        """Test static snapshot creation."""
        from src.visualization.animator import AttackAnimator

        animator = AttackAnimator()
        fig = animator.create_static_snapshot(
            sample_network_data,
            ["internet", "fw-dmz"],
            title="Test Snapshot",
        )

        assert fig is not None
        assert len(fig.data) == 2  # Edge and node traces

    def test_stage_to_node_mapping(self, sample_network_data):
        """Test stage to node mapping."""
        from src.visualization.animator import AttackAnimator

        animator = AttackAnimator()
        G = animator._build_network_graph(sample_network_data)

        node = animator._stage_to_node("INITIAL_ACCESS", G, set())

        assert node is not None
        # Should return a node in USER_SEGMENT


# Sankey Diagram Tests


class TestSankeyGenerator:
    """Tests for Sankey diagram generator."""

    def test_generator_initialization(self):
        """Test generator initialization."""
        from src.visualization.graphs import SankeyGenerator

        gen = SankeyGenerator()

        assert gen.stage_colors is not None
        assert gen.layer_colors is not None

    def test_create_attack_flow_sankey(self, sample_simulation_results):
        """Test attack flow Sankey creation."""
        from src.visualization.graphs import SankeyGenerator

        gen = SankeyGenerator()
        fig = gen.create_attack_flow_sankey(sample_simulation_results)

        assert fig is not None
        assert len(fig.data) == 1

    def test_create_attack_flow_sankey_empty(self):
        """Test attack flow Sankey with empty results."""
        from src.visualization.graphs import SankeyGenerator

        gen = SankeyGenerator()
        fig = gen.create_attack_flow_sankey([])

        assert fig is not None
        # Should show empty message

    def test_create_detection_layer_sankey(self, sample_simulation_results):
        """Test detection layer Sankey creation."""
        from src.visualization.graphs import SankeyGenerator

        gen = SankeyGenerator()
        fig = gen.create_detection_layer_sankey(sample_simulation_results)

        assert fig is not None

    def test_create_detection_layer_sankey_empty(self):
        """Test detection layer Sankey with empty results."""
        from src.visualization.graphs import SankeyGenerator

        gen = SankeyGenerator()
        fig = gen.create_detection_layer_sankey([])

        assert fig is not None

    def test_create_stage_distribution_chart(self, sample_simulation_results):
        """Test stage distribution chart creation."""
        from src.visualization.graphs import SankeyGenerator

        gen = SankeyGenerator()
        fig = gen.create_stage_distribution_chart(sample_simulation_results)

        assert fig is not None
        assert len(fig.data) == 1

    def test_normalize_stage(self):
        """Test stage name normalization."""
        from src.visualization.graphs import SankeyGenerator

        gen = SankeyGenerator()

        assert gen._normalize_stage("INITIAL_ACCESS") == "INITIAL_ACCESS"
        assert gen._normalize_stage("initial") == "INITIAL_ACCESS"
        assert gen._normalize_stage("RECON") == "RECONNAISSANCE"
        assert gen._normalize_stage("C&C") == "C2"
        assert gen._normalize_stage("unknown") is None


# CLI Command Tests


class TestCLIDashboardCommand:
    """Tests for dashboard CLI command."""

    def test_dashboard_command_exists(self):
        """Test that dashboard command is registered."""
        from src.main import create_parser

        parser = create_parser()
        args = parser.parse_args(["dashboard", "--help"])

        # This should not raise an error

    def test_run_dashboard_function(self):
        """Test run_dashboard function exists."""
        from src.main import run_dashboard

        assert callable(run_dashboard)


class TestCLIAnimateCommand:
    """Tests for animate CLI command."""

    def test_animate_command_exists(self):
        """Test that animate command is registered."""
        from src.main import create_parser

        parser = create_parser()
        args = parser.parse_args(["animate", "--help"])

        # This should not raise an error

    def test_run_animation_function(self):
        """Test run_animation function exists."""
        from src.main import run_animation

        assert callable(run_animation)


class TestCLIDemoCommand:
    """Tests for demo CLI command."""

    def test_demo_command_exists(self):
        """Test that demo command is registered."""
        from src.main import create_parser

        parser = create_parser()
        args = parser.parse_args(["demo", "--help"])

        # This should not raise an error

    def test_demo_command_scenarios(self):
        """Test demo command with different scenarios."""
        from src.main import create_parser

        parser = create_parser()

        for scenario in ["phishing", "apt", "insider", "ransomware"]:
            args = parser.parse_args(["demo", "-s", scenario, "-n", "10"])
            assert args.scenario == scenario


# Integration Tests


class TestVisualizationIntegration:
    """Integration tests for visualization module."""

    def test_import_all_modules(self):
        """Test that all visualization modules can be imported."""
        from src.visualization import (
            AttackAnimator,
            ReportGenerator,
            SankeyGenerator,
            create_control_panel,
            create_dashboard,
            create_metrics_panel,
            create_network_graph,
        )

        assert AttackAnimator is not None
        assert ReportGenerator is not None
        assert SankeyGenerator is not None

    def test_create_dashboard(self):
        """Test dashboard creation."""
        from src.visualization.dash_app import create_dashboard

        app = create_dashboard()

        assert app is not None
        assert app.layout is not None


# Performance Tests


class TestVisualizationPerformance:
    """Performance tests for visualization components."""

    def test_sankey_with_many_results(self, sample_simulation_results):
        """Test Sankey generation with many results."""
        from src.visualization.graphs import SankeyGenerator

        # Create 100 results
        many_results = []
        for i in range(100):
            result = sample_simulation_results[i % len(sample_simulation_results)].copy()
            result["run_id"] = i
            many_results.append(result)

        gen = SankeyGenerator()
        fig = gen.create_attack_flow_sankey(many_results)

        assert fig is not None

    def test_animation_with_large_network(self):
        """Test animation with large network."""
        from src.visualization.animator import AttackAnimator

        # Create a large network
        large_network = {
            "nodes": [
                {"id": f"node_{i}", "zone": "SERVER_SEGMENT", "type": "server"}
                for i in range(50)
            ],
            "edges": [
                {"source": f"node_{i}", "target": f"node_{i+1}"}
                for i in range(49)
            ],
        }

        animator = AttackAnimator()
        G = animator._build_network_graph(large_network)

        assert len(G.nodes()) == 50
        assert len(G.edges()) == 49

    def test_dashboard_load_time(self):
        """Test dashboard load time is under 3 seconds."""
        import time
        from src.visualization.dash_app import create_dashboard

        start = time.time()
        app = create_dashboard()
        elapsed = time.time() - start

        assert elapsed < 3.0, f"Dashboard load time {elapsed:.2f}s exceeds 3s limit"

    def test_animation_render_time(self):
        """Test animation render time is under 5 seconds."""
        import time
        from src.visualization.animator import AttackAnimator

        # Create test network and attack data
        network_data = {
            "nodes": [
                {"id": "internet", "zone": "INTERNET", "type": "external"},
                {"id": "fw", "zone": "DMZ", "type": "firewall"},
                {"id": "server", "zone": "DMZ", "type": "server"},
                {"id": "dc", "zone": "SERVER_SEGMENT", "type": "domain_controller"},
            ],
            "edges": [
                {"source": "internet", "target": "fw"},
                {"source": "fw", "target": "server"},
                {"source": "server", "target": "dc"},
            ],
        }

        attack_events = [
            {"timestamp": 0, "stage": "RECONNAISSANCE", "node": "internet"},
            {"timestamp": 10, "stage": "INITIAL_ACCESS", "node": "internet"},
            {"timestamp": 20, "stage": "EXECUTION", "node": "fw"},
            {"timestamp": 30, "stage": "PERSISTENCE", "node": "server"},
            {"timestamp": 40, "stage": "PRIVILEGE_ESCALATION", "node": "dc"},
        ]

        animator = AttackAnimator()

        start = time.time()
        # Create animation with HTML output
        html = animator.create_animation(network_data, attack_events, output_path=None)
        elapsed = time.time() - start

        assert elapsed < 5.0, f"Animation render time {elapsed:.2f}s exceeds 5s limit"
        assert html is not None

    def test_100_simulation_results(self):
        """Test visualization with 100+ simulation results."""
        from src.visualization.graphs import SankeyGenerator

        # Create 100 simulation results
        many_results = []
        stages = [
            "RECONNAISSANCE", "INITIAL_ACCESS", "EXECUTION",
            "PERSISTENCE", "PRIVILEGE_ESCALATION", "DEFENSE_EVASION",
            "CREDENTIAL_ACCESS", "DISCOVERY", "LATERAL_MOVEMENT", "IMPACT"
        ]

        for i in range(120):
            num_stages = (i % 10) + 1
            result = {
                "run_id": i,
                "success": i % 3 != 0,
                "time_to_compromise": 50.0 + (i * 2),
                "time_to_detect": 40.0 + (i * 1.5) if i % 4 != 0 else None,
                "attack_path": stages[:num_stages],
                "compromised_nodes": [f"node_{j}" for j in range((i % 5) + 1)],
                "detected": i % 4 != 0,
            }
            many_results.append(result)

        gen = SankeyGenerator()

        # Test attack flow Sankey
        fig = gen.create_attack_flow_sankey(many_results)
        assert fig is not None

        # Test detection layer Sankey
        fig_det = gen.create_detection_layer_sankey(many_results)
        assert fig_det is not None
