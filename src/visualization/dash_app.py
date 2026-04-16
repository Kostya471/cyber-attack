"""
Dash dashboard application for cyber attack simulation.

This module provides:
- Main Dash application with callbacks
- Integration of all visualization components
- Simulation execution and results display
"""

from __future__ import annotations

import json
import os
import sys
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional

import dash
import networkx as nx
import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, callback_context, dcc, html
from dash.exceptions import PreventUpdate

from src.visualization.animator import AttackAnimator
from src.visualization.components import (
    create_control_panel,
    create_header,
    create_metrics_panel,
    create_network_graph,
    create_risk_score_gauge,
    format_confidence_interval,
    format_metric_value,
    create_security_config_panel,
)
from src.visualization.graphs import SankeyGenerator


# Global state
SIMULATION_RESULTS = []
CURRENT_NETWORK_DATA = None
NODE_SECURITY_CONFIG: Dict[str, Any] = {}
SIMULATION_NODE_CONFIG_APPLIED = False


def _build_network_graph(network_data: Dict[str, Any]) -> nx.Graph:
    """
    Build a NetworkX graph from network data.
    
    Args:
        network_data: Network configuration
        
    Returns:
        NetworkX graph
    """
    G = nx.Graph()
    
    # Add nodes
    for node in network_data.get("nodes", []):
        node_id = node.get("id") or node.get("hostname", "unknown")
        G.add_node(
            node_id,
            zone=node.get("zone", "default"),
            node_type=node.get("type", node.get("operating_system", "unknown")),
        )
    
    # Add edges
    for edge in network_data.get("edges", []):
        dest = edge.get("target") or edge.get("destination", "")
        G.add_edge(edge["source"], dest)
    
    return G


def _calculate_layout(G: nx.Graph) -> Dict[str, tuple]:
    """
    Calculate layout positions for nodes.
    
    Args:
        G: NetworkX graph
        
    Returns:
        Dictionary mapping node names to (x, y) positions
    """
    return nx.spring_layout(G, k=2, iterations=50, seed=42)


def create_dashboard_animation_figure(
    network_data: Dict[str, Any],
    simulation_results: List[Dict[str, Any]],
    max_frames: int = 15,
) -> go.Figure:
    """
    Create lightweight Plotly Figure for dashboard animation.
    
    Does NOT save to file - returns Figure object directly.
    Memory-optimized: only stores changed nodes per frame.
    
    Args:
        network_data: Network configuration with nodes and edges
        simulation_results: List of simulation results with attack paths
        max_frames: Maximum number of animation frames (default 15)
        
    Returns:
        Plotly Figure object for animation
    """
    # Extract attack path from first result
    attack_path = None
    for result in simulation_results:
        if result.get("attack_path"):
            attack_path = result["attack_path"]
            break
    
    if not attack_path or len(attack_path) < 2:
        # Return placeholder figure
        fig = go.Figure()
        fig.add_annotation(
            text="No attack path data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16)
        )
        return fig
    
    # Deduplicate consecutive nodes in attack path
    deduplicated_path = []
    for node in attack_path:
        if not deduplicated_path or deduplicated_path[-1] != node:
            deduplicated_path.append(node)
    
    # Limit frames to max_frames for memory efficiency
    frame_step = max(1, len(deduplicated_path) // max_frames)
    limited_path = deduplicated_path[::frame_step][:max_frames]
    
    # Build network graph
    G = _build_network_graph(network_data)
    pos = _calculate_layout(G)
    
    # Create base figure
    fig = go.Figure()
    
    # Add edges (static, drawn once)
    edge_x, edge_y = [], []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    
    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y,
        mode='lines',
        line=dict(width=1, color='#cccccc'),
        hoverinfo='none',
        showlegend=False,
    ))
    
    # Add nodes with initial colors (all green = safe)
    node_names = list(G.nodes())
    node_x = [pos[n][0] for n in node_names]
    node_y = [pos[n][1] for n in node_names]
    
    # Initial colors (all green for safe)
    node_colors = ['#44ff44'] * len(node_names)
    
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        marker=dict(size=15, color=node_colors),
        text=node_names,
        textposition="top center",
        hoverinfo='text',
        showlegend=False,
    ))
    
    # Create animation frames - progressive compromise
    # IMPORTANT: Frame traces must match base figure trace count (2 traces)
    frames = []
    for i in range(len(limited_path)):
        # Nodes compromised up to this frame
        compromised_so_far = set(limited_path[:i+1])
        
        # Calculate colors for this frame
        frame_colors = [
            '#ff4444' if name in compromised_so_far else '#44ff44'
            for name in node_names
        ]
        
        # Frame with 2 traces matching base figure:
        # Trace 0: Edges (static - same as base)
        # Trace 1: Nodes with updated colors
        frames.append(go.Frame(
            name=f'frame{i}',
            data=[
                go.Scatter(
                    x=edge_x, y=edge_y,
                    mode='lines',
                    line=dict(width=1, color='#cccccc'),
                    hoverinfo='none',
                    showlegend=False,
                ),  # Trace 0: Edges unchanged (static)
                go.Scatter(
                    x=node_x, y=node_y,
                    mode='markers+text',
                    marker=dict(size=15, color=frame_colors),
                    text=node_names,
                    textposition="top center",
                    hoverinfo='text',
                    showlegend=False,
                )  # Trace 1: Nodes with updated colors
            ],
            layout=dict(title=f'Attack Progression: Step {i+1}/{len(limited_path)}')
        ))
    
    fig.frames = frames
    
    # Debug logging for animation verification
    import sys
    print(f"=== ANIMATION DEBUG ===", file=sys.stderr)
    print(f"Base figure traces: {len(fig.data)}", file=sys.stderr)
    print(f"Frame count: {len(frames)}", file=sys.stderr)
    print(f"Frame 0 traces: {len(frames[0].data) if frames else 0}", file=sys.stderr)
    print(f"Frame structure matches base: {len(frames[0].data) == len(fig.data) if frames else False}", file=sys.stderr)
    if len(frames) > 1:
        first_colors = frames[0].data[1].marker.color if frames[0].data[1] else []
        last_colors = frames[-1].data[1].marker.color if frames[-1].data[1] else []
        print(f"Frame 1 ≠ Frame {len(frames)}: {first_colors != last_colors}", file=sys.stderr)
    print(f"=== END ANIMATION DEBUG ===", file=sys.stderr)
    
    # Add animation controls
    fig.update_layout(
        showlegend=False,
        width=800,
        height=500,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        title="Анимация прогресса атаки",
        updatemenus=[{
            'type': 'buttons',
            'showactive': False,
            'y': 0,
            'x': 0.1,
            'xanchor': 'right',
            'yanchor': 'top',
            'buttons': [
                dict(
                    label='▶ Play',
                    method='animate',
                    args=[None, {
                        'frame': {'duration': 500, 'redraw': False},
                        'fromcurrent': True,
                        'transition': {'duration': 300}
                    }]
                ),
                dict(
                    label='⏸ Pause',
                    method='animate',
                    args=[[None], {
                        'frame': {'duration': 0, 'redraw': False},
                        'mode': 'immediate',
                        'transition': {'duration': 0}
                    }]
                )
            ]
        }],
        sliders=[{
            'active': 0,
            'yanchor': 'top',
            'xanchor': 'left',
            'currentvalue': {
                'prefix': 'Step: ',
                'visible': True,
                'xanchor': 'right'
            },
            'transition': {'duration': 300},
            'pad': {'b': 10, 't': 50},
            'len': 0.9,
            'x': 0.05,
            'y': 0,
            'steps': [
                {'args': [[f'frame{i}'], {'frame': {'duration': 300, 'redraw': False}, 'mode': 'immediate'}],
                 'label': str(i+1),
                 'method': 'animate'}
                for i in range(len(frames))
            ]
        }]
    )
    
    # Log memory usage
    fig_size = sys.getsizeof(str(fig)) / 1024
    print(f"=== ANIMATION SIZE ===")
    print(f"Frames: {len(fig.frames) if hasattr(fig, 'frames') else 0}")
    print(f"Size: {fig_size:.1f}KB")
    print(f"Status: {'OK' if fig_size < 100 else 'TOO LARGE - Consider reducing max_frames'}")
    
    return fig


def create_dashboard(
    port: int = 8050,
    debug: bool = False,
    host: str = "127.0.0.1",
) -> Dash:
    """
    Create and configure the Dash dashboard application.
    
    Args:
        port: Port number for the dashboard server
        debug: Enable debug mode
        host: Host address to bind to
        
    Returns:
        Configured Dash application
    """
    # Create Dash app
    app = dash.Dash(
        __name__,
        title="Панель управления симулятором кибератак",
        suppress_callback_exceptions=True,
    )
    
    # App layout
    app.layout = html.Div(
        className="dashboard-container",
        children=[
            # Header
            create_header(),
            
            # Tabs
            dcc.Tabs(
                id="main-tabs",
                value="dashboard-tab",
                children=[
                    dcc.Tab(
                        label="Панель управления",
                        value="dashboard-tab",
                        children=[
                            # Main content area
                            html.Div(
                                className="main-content",
                                children=[
                                    # Left column: Control panel
                                    html.Div(
                                        className="left-column",
                                        children=[
                                            create_control_panel(),
                                            # Network graph
                                            html.Div(
                                                className="network-graph-container",
                                                children=[
                                                    html.H3("Топология сети"),
                                                    html.Div(id="network-graph-output"),
                                                ],
                                            ),
                                        ],
                                    ),
                                    
                                    # Right column: Metrics and visualizations
                                    html.Div(
                                        className="right-column",
                                        children=[
                                            create_metrics_panel(),
                                            # Animation container
                                            html.Div(
                                                id="animation-container",
                                                className="animation-container",
                                                children=[
                                                    html.H3("Анимация атаки"),
                                                    html.Div(id="animation-placeholder"),
                                                ],
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                    dcc.Tab(
                        label="Конфигурация безопасности",
                        value="security-tab",
                        children=[
                            create_security_config_panel(),
                        ],
                    ),
                ],
            ),
            
            # Hidden stores for state
            dcc.Store(id="simulation-store", data=[]),
            dcc.Store(id="metrics-store", data={}),
            dcc.Store(id="security-config-store", data={}, storage_type="local"),
        ],
    )
    
    # Register callbacks
    register_callbacks(app)
    
    return app


def register_callbacks(app: Dash) -> None:
    """
    Register all Dash callbacks for the dashboard.
    
    Args:
        app: Dash application instance
    """
    
    @app.callback(
        Output("n-runs-output", "children"),
        Input("n-runs-slider", "value"),
    )
    def update_runs_display(value: int) -> str:
        """Update the runs slider output display."""
        return f"Selected: {value} runs"
    
    @app.callback(
        Output("network-graph-output", "children"),
        Input("network-config-selector", "value"),
    )
    def update_network_graph(network_config: str) -> html.Div:
        """
        Update the network graph when the user changes the network configuration.
        
        Args:
            network_config: Path to network configuration JSON file
            
        Returns:
            html.Div containing the network graph
        """
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"Updating network graph with config: {network_config}")
        return html.Div(create_network_graph(network_config))
    
    @app.callback(
        [
            Output("mttc-value", "children"),
            Output("mttc-ci", "children"),
            Output("asr-value", "children"),
            Output("detection-rate-value", "children"),
            Output("cae-value", "children"),
            Output("risk-score-gauge", "figure"),
            Output("attack-flow-sankey", "figure"),
            Output("detection-layer-sankey", "figure"),
            Output("simulation-store", "data"),
            Output("metrics-store", "data"),
            Output("simulation-progress", "children"),
            Output("run-simulation-button", "children"),
        ],
        [
            Input("run-simulation-button", "n_clicks"),
        ],
        [
            State("network-config-selector", "value"),
            State("attacker-profile-selector", "value"),
            State("n-runs-slider", "value"),
            State("random-seed-input", "value"),
            State("human-factor-toggle", "value"),
            State("rl-agent-toggle", "value"),
            State("security-config-store", "data"),
        ],
        prevent_initial_call=True,
    )
    def run_simulation(
        n_clicks: int,
        network_config: str,
        attacker_profile: str,
        n_runs: int,
        seed: int,
        human_factor: List[str],
        rl_agent: List[str],
        security_config: Dict[str, Any],
    ) -> tuple:
        """
        Run simulation with the given parameters.
        
        Returns:
            Tuple of 12 output values for all callbacks
        """
        global SIMULATION_RESULTS, CURRENT_NETWORK_DATA
        
        # Debug: print input parameters on callback entry
        print(f"\n=== CALLBACK ENTRY: run_simulation ===")
        print(f"  n_clicks={n_clicks}, network_config={network_config}")
        print(f"  attacker_profile={attacker_profile}, n_runs={n_runs}")
        print(f"  seed={seed}, human_factor={human_factor}, rl_agent={rl_agent}")
        
        ctx = callback_context
        
        if not ctx.triggered:
            raise PreventUpdate
        
        if n_clicks == 0:
            raise PreventUpdate
        
        # Update button state
        button_text = "Выполняется..."
        
        try:
            # Load configurations
            config = _load_json(network_config)
            attacker = _load_json(attacker_profile)
            
            if not config or not attacker:
                error_msg = "Ошибка загрузки конфигураций"
                print(f"=== CALLBACK ERROR: {error_msg} ===")
                return _get_error_outputs(error_msg, button_text)
            
            # Get network data using network resolver
            try:
                from src.config.network_resolver import resolve_network, ConfigurationError
                try:
                    network_data = resolve_network(config)
                    CURRENT_NETWORK_DATA = network_data
                except ConfigurationError as e:
                    error_msg = f"Ошибка конфигурации сети: {e}"
                    print(f"=== CALLBACK ERROR: {error_msg} ===")
                    return _get_error_outputs(error_msg, button_text)
            except ImportError:
                # Fallback to old behavior if network_resolver not available
                network_data = config.get("network", config)
                CURRENT_NETWORK_DATA = network_data
            
            # Check for RL agent and handle model loading gracefully
            use_rl = "enabled" in rl_agent
            rl_model_path = Path(__file__).parent.parent / "models" / "rl_attacker_v1.0.zip"
            
            if use_rl:
                if not rl_model_path.exists():
                    print(f"=== RL MODEL WARNING: {rl_model_path} not found, disabling RL ===")
                    use_rl = False
                    rl_agent = []
                else:
                    print(f"=== RL MODEL INFO: Found model at {rl_model_path} ===")
            
            # Run simulation
            from src.simulator.engine import SimulationEngine
            from src.models.network import Network
            from src.metrics.security import AdvancedSecurityMetrics
            from src.simulator.stages import AttackStageGraph
            from src.simulator.beta_distribution import BetaDistribution
            
            network = Network(**network_data)
            
            engine = SimulationEngine(
                network=network,
                attacker_profile=attacker,
                config=config.get("engine_config", {}),
            )
            
            # Run Monte Carlo with node security config if applied
            node_config = security_config if SIMULATION_NODE_CONFIG_APPLIED and security_config else None
            if node_config:
                print(f"=== USING NODE SECURITY CONFIG: {list(node_config.keys())} ===")
            results = engine.run_monte_carlo(n_runs=n_runs, base_seed=seed, node_security_config=node_config)
            
            # Store results globally
            SIMULATION_RESULTS = [
                {
                    "run_id": r.run_id,
                    "success": r.success,
                    "time_to_compromise": r.time_to_compromise,
                    "time_to_detect": r.time_to_detect,
                    "attack_path": r.attack_path,
                    "compromised_nodes": r.compromised_nodes,
                    "detected": r.detected,
                }
                for r in results
            ]
            
            # Calculate metrics
            metrics = AdvancedSecurityMetrics(
                stage_graph=AttackStageGraph(),
                beta_dist=BetaDistribution(1.0, 1.0),
            )
            full_report = metrics.calculate_full_report(results)
            
            # Format outputs
            mttc = full_report.get("mttc", {})
            mttc_value = format_metric_value(mttc.get("mean", 0), "s")
            mttc_ci = f"95% CI: [{mttc.get('ci_95', [0, 0])[0]:.2f}, {mttc.get('ci_95', [0, 0])[1]:.2f}]"
            
            asr = full_report.get("attack_success_rate", 0)
            asr_value = format_metric_value(asr * 100, "%", 1)
            
            detection_rate = full_report.get("detection_rate", 0)
            detection_value = format_metric_value(detection_rate * 100, "%", 1)
            
            cae = full_report.get("critical_asset_exposure", {})
            # Format as percentage (e.g., "25%") instead of "X/Y" format
            # Use 'exposure' key (not 'exposure_rate') per data structure spec
            # FIX: Clamp value to [0, 100] and use 1 decimal place
            exposure_rate = cae.get("exposure", 0)
            exposure_percent = min(100, max(0, exposure_rate * 100))  # Clamp to [0, 100]
            cae_value = f"{exposure_percent:.1f}%"
            
            # Debug logging
            print(f"=== CAE DEBUG ===")
            print(f"exposure_rate: {exposure_rate}")
            print(f"exposure_percent: {exposure_percent}")
            print(f"cae_value: {cae_value}")
            
            risk_score = full_report.get("risk_score", 0)
            risk_gauge = create_risk_score_gauge(risk_score)
            
            # Create Sankey diagrams
            sankey_gen = SankeyGenerator()
            attack_flow_sankey = sankey_gen.create_attack_flow_sankey(SIMULATION_RESULTS)
            detection_sankey = sankey_gen.create_detection_layer_sankey(SIMULATION_RESULTS)
            
            # Update progress
            progress = html.Div(
                className="progress-complete",
                children=["✓ Моделирование завершено"],
            )
            
            button_text = "Запустить моделирование"
            
            print(f"=== CALLBACK SUCCESS: returning 12 outputs ===\n")
            
            return (
                mttc_value,
                mttc_ci,
                asr_value,
                detection_value,
                cae_value,
                risk_gauge,
                attack_flow_sankey,
                detection_sankey,
                SIMULATION_RESULTS,
                full_report,
                progress,
                button_text,
            )
            
        except Exception as e:
            print(f"=== CALLBACK ERROR ===")
            print(traceback.format_exc())
            print(f"=== END CALLBACK ERROR ===")
            
            # Truncate error message for user display (max 100 chars)
            error_msg = f"Ошибка: {str(e)[:100]}"
            return _get_error_outputs(error_msg, "Запустить моделирование")
    
    @app.callback(
        Output("animation-placeholder", "children"),
        [
            Input("simulation-store", "data"),
        ],
        [
            State("network-config-selector", "value"),
        ],
    )
    def update_animation(
        simulation_data: List[Dict],
        network_config: str,
    ) -> html.Div:
        """
        Update the animation display when new simulation results are available.
        
        Args:
            simulation_data: Stored simulation results
            network_config: Selected network configuration
            
        Returns:
            HTML div containing the animation
        """
        global CURRENT_NETWORK_DATA
        
        if not simulation_data:
            return html.Div(
                className="animation-placeholder",
                children=["Run a simulation to see the attack animation"],
            )
        
        try:
            if CURRENT_NETWORK_DATA is None:
                config = _load_json(network_config)
                if config:
                    CURRENT_NETWORK_DATA = config.get("network", config)
            
            if CURRENT_NETWORK_DATA is None:
                return html.Div("No network data available")
            
            # FIX: Create Plotly Figure directly (not file path)
            # This is memory-optimized for dashboard use
            fig = create_dashboard_animation_figure(
                CURRENT_NETWORK_DATA,
                simulation_data,
                max_frames=15,  # Limit for memory efficiency
            )
            
            return dcc.Graph(
                id="attack-animation-graph",
                figure=fig,  # Plotly Figure object (not string path)
                style={"height": "400px"},
            )
            
        except Exception as e:
            print(f"Animation error: {traceback.format_exc()}")
            return html.Div(f"Ошибка анимации: {str(e)}")
    
    @app.callback(
        Output("export-results-button", "children"),
        [
            Input("export-results-button", "n_clicks"),
        ],
        [
            State("simulation-store", "data"),
            State("metrics-store", "data"),
        ],
    )
    def export_results(
        n_clicks: int,
        simulation_data: List[Dict],
        metrics_data: Dict,
    ) -> str:
        """
        Export simulation results to file.
        
        Args:
            n_clicks: Button click count
            simulation_data: Simulation results
            metrics_data: Calculated metrics
            
        Returns:
            Button text
        """
        if n_clicks == 0 or not simulation_data:
            return "Экспортировать результаты"
        
        try:
            # Create export directory
            export_dir = Path("results/exports")
            export_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate filename with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Save results JSON
            results_path = export_dir / f"simulation_results_{timestamp}.json"
            export_data = {
                "results": simulation_data,
                "metrics": metrics_data,
                "exported_at": datetime.now().isoformat(),
            }
            
            with open(results_path, "w") as f:
                json.dump(export_data, f, indent=2, default=str)
            
            return f"Exported!"
            
        except Exception as e:
            return "Экспорт не удался"

    @app.callback(
        Output("security-node-selector", "options"),
        Input("network-config-selector", "value"),
    )
    def update_node_selector(network_config: str) -> List[Dict[str, Any]]:
        """Populate node selector dropdown from network config."""
        global CURRENT_NETWORK_DATA
        
        if not network_config:
            return []
        
        try:
            config = _load_json(network_config)
            if not config:
                return []
            
            from src.config.network_resolver import resolve_network, ConfigurationError
            try:
                network_data = resolve_network(config)
                CURRENT_NETWORK_DATA = network_data
            except ConfigurationError:
                network_data = config.get("network", config)
                CURRENT_NETWORK_DATA = network_data
            
            nodes = network_data.get("nodes", [])
            options = [
                {"label": node.get("hostname", node.get("id", "unknown")), "value": node.get("hostname", node.get("id", "unknown"))}
                for node in nodes
            ]
            return options
        except Exception:
            return []
    
    @app.callback(
        [
            Output("security-status-message", "children"),
            Output("security-config-store", "data"),
            Output("current-config-display", "children"),
            Output("simulation-config-applied-indicator", "children"),
            Output("simulation-config-applied-indicator", "style"),
        ],
        [
            Input("apply-to-node-button", "n_clicks"),
            Input("apply-to-simulation-button", "n_clicks"),
            Input("reset-config-button", "n_clicks"),
            Input("save-config-button", "n_clicks"),
            Input("load-config-button", "n_clicks"),
        ],
        [
            State("security-node-selector", "value"),
            State("detection-probability-input", "value"),
            State("exploitation-difficulty-input", "value"),
            State("security-effectiveness-input", "value"),
            State("patch-status-dropdown", "value"),
            State("security-config-store", "data"),
        ],
    )
    def handle_security_config_actions(
        apply_node_clicks: int,
        apply_sim_clicks: int,
        reset_clicks: int,
        save_clicks: int,
        load_clicks: int,
        selected_node: Optional[str],
        detection_prob: Optional[float],
        exploitation_diff: Optional[float],
        security_eff: Optional[float],
        patch_status: Optional[str],
        current_config: Dict[str, Any],
    ) -> tuple:
        """Handle security configuration actions."""
        global NODE_SECURITY_CONFIG, SIMULATION_NODE_CONFIG_APPLIED
        
        ctx = callback_context
        if not ctx.triggered:
            raise PreventUpdate
        
        button_id = ctx.triggered[0]["prop_id"].split(".")[0]
        
        applied_indicator = "✓ Конфигурация применена к симуляции"
        applied_style = {"display": "block", "color": "green", "fontWeight": "bold", "marginTop": "10px"}
        hidden_style = {"display": "none"}
        
        if button_id == "apply-to-node-button":
            if not selected_node:
                return "Ошибка: Выберите узел", dash.no_update, dash.no_update, dash.no_update, dash.no_update
            
            if detection_prob is None or not (0.0 <= detection_prob <= 1.0):
                return "Ошибка: Неверное значение вероятности обнаружения", dash.no_update, dash.no_update, dash.no_update, dash.no_update
            
            if exploitation_diff is None or not (0.0 <= exploitation_diff <= 1.0):
                return "Ошибка: Неверное значение сложности эксплуатации", dash.no_update, dash.no_update, dash.no_update, dash.no_update
            
            if security_eff is None or not (0.0 <= security_eff <= 1.0):
                return "Ошибка: Неверное значение эффективности защиты", dash.no_update, dash.no_update, dash.no_update, dash.no_update
            
            node_config = {
                "detection_probability": detection_prob,
                "exploitation_difficulty": exploitation_diff,
                "security_effectiveness": security_eff,
                "patch_status": patch_status or "not_patched",
            }
            
            NODE_SECURITY_CONFIG[selected_node] = node_config
            
            config_json = json.dumps(NODE_SECURITY_CONFIG, indent=2)
            return f"Конфигурация применена к узлу {selected_node}", NODE_SECURITY_CONFIG, config_json, dash.no_update, dash.no_update
        
        elif button_id == "apply-to-simulation-button":
            if not NODE_SECURITY_CONFIG:
                return "Ошибка: Нет конфигурации для применения", dash.no_update, dash.no_update, dash.no_update, dash.no_update
            
            SIMULATION_NODE_CONFIG_APPLIED = True
            config_json = json.dumps(NODE_SECURITY_CONFIG, indent=2)
            return "Конфигурация применена к симуляции", NODE_SECURITY_CONFIG, config_json, applied_indicator, applied_style
        
        elif button_id == "reset-config-button":
            NODE_SECURITY_CONFIG = {}
            SIMULATION_NODE_CONFIG_APPLIED = False
            return "Конфигурация сброшена", {}, "{}", dash.no_update, dash.no_update
        
        elif button_id == "save-config-button":
            try:
                security_dir = Path("configs/security")
                security_dir.mkdir(parents=True, exist_ok=True)
                
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"security_config_{timestamp}.json"
                filepath = security_dir / filename
                
                save_data = {
                    "configs": NODE_SECURITY_CONFIG,
                    "saved_at": datetime.now().isoformat(),
                }
                
                with open(filepath, "w") as f:
                    json.dump(save_data, f, indent=2)
                
                return f"Конфигурация сохранена: {filename}", dash.no_update, dash.no_update, dash.no_update, dash.no_update
            except Exception as e:
                return f"Ошибка сохранения: {str(e)}", dash.no_update, dash.no_update, dash.no_update, dash.no_update
        
        elif button_id == "load-config-button":
            try:
                security_dir = Path("configs/security")
                if not security_dir.exists():
                    return "Ошибка: Директория configs/security не существует", dash.no_update, dash.no_update, dash.no_update, dash.no_update
                
                json_files = list(security_dir.glob("security_config_*.json"))
                if not json_files:
                    return "Ошибка: Файлы конфигурации не найдены", dash.no_update, dash.no_update, dash.no_update, dash.no_update
                
                latest_file = max(json_files, key=lambda p: p.stat().st_mtime)
                
                with open(latest_file, "r") as f:
                    load_data = json.load(f)
                
                NODE_SECURITY_CONFIG = load_data.get("configs", {})
                
                config_json = json.dumps(NODE_SECURITY_CONFIG, indent=2)
                return f"Загружена конфигурация из {latest_file.name}", NODE_SECURITY_CONFIG, config_json, dash.no_update, dash.no_update
            except Exception as e:
                return f"Ошибка загрузки: {str(e)}", dash.no_update, dash.no_update, dash.no_update, dash.no_update
        
        return "", dash.no_update, dash.no_update, dash.no_update, dash.no_update


def _load_json(file_path: str) -> Optional[Dict[str, Any]]:
    """
    Load a JSON configuration file.
    
    Args:
        file_path: Path to the JSON file
        
    Returns:
        Loaded dictionary or None on error
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return None
        
        with open(path, "r") as f:
            return json.load(f)
    except Exception:
        return None


def _get_empty_outputs() -> tuple:
    """
    Get empty output values for callbacks.
    
    Returns:
        Tuple of 11 empty/default values (excluding button_text)
    """
    return (
        "N/A",  # mttc-value
        "95% CI: N/A",  # mttc-ci
        "N/A",  # asr-value
        "N/A",  # detection-rate-value
        "N/A",  # cae-value
        create_risk_score_gauge(0),  # risk-score-gauge
        SankeyGenerator().create_attack_flow_sankey([]),  # attack-flow-sankey
        SankeyGenerator().create_detection_layer_sankey([]),  # detection-layer-sankey
        [],  # simulation-store
        {},  # metrics-store
        html.Div(),  # simulation-progress
    )


def _get_error_outputs(error_message: str, button_text: str) -> tuple:
    """
    Get error output values for callbacks - returns exactly 12 values.
    
    Args:
        error_message: Error message to display in simulation-progress
        button_text: Text for the run simulation button
        
    Returns:
        Tuple of 12 values for all callback outputs
    """
    return (
        dash.no_update,  # mttc-value
        dash.no_update,  # mttc-ci
        dash.no_update,  # asr-value
        dash.no_update,  # detection-rate-value
        dash.no_update,  # cae-value
        dash.no_update,  # risk-score-gauge
        dash.no_update,  # attack-flow-sankey
        dash.no_update,  # detection-layer-sankey
        dash.no_update,  # simulation-store
        dash.no_update,  # metrics-store
        html.Div(error_message, className="error-message"),  # simulation-progress with error
        button_text,  # run-simulation-button
    )


def run_dashboard(
    port: int = 8050,
    debug: bool = False,
    host: str = "127.0.0.1",
) -> None:
    """
    Run the dashboard application.
    
    Args:
        port: Port number
        debug: Enable debug mode
        host: Host address
    """
    print(f"\n[DEBUG] run_dashboard() called")
    print(f"[DEBUG] port={port}, debug={debug}, host={host}")
    
    try:
        app = create_dashboard(port=port, debug=debug, host=host)
        
        print(f"[DEBUG] Dashboard created successfully")
        print(f"\n{'='*60}")
        print("Панель управления симулятором кибератак")
        print(f"{'='*60}")
        print(f"Starting dashboard at http://{host}:{port}")
        print("Press Ctrl+C to stop the server")
        print(f"{'='*60}\n")
        
        app.run(debug=debug, host=host, port=port)
        
        print("\nDashboard server stopped")
        
    except Exception as e:
        print(f"\n[ERROR] Dashboard crashed: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    run_dashboard()
