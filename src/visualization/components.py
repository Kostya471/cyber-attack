"""
Reusable UI components for the cyber attack simulation dashboard.

This module provides:
- Control panel components
- Metrics panel components
- Network graph visualization components
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import plotly.graph_objects as go
from dash import dcc, html
from plotly.subplots import make_subplots


def create_control_panel() -> html.Div:
    """
    Create the main control panel for simulation configuration.
    
    Returns:
        Dash HTML div containing the control panel
    """
    return html.Div(
        id="control-panel",
        className="control-panel",
        children=[
            html.H3("Элементы управления симуляцией", className="panel-title"),
            
            # Network config selector
            html.Label("Конфигурация сети"),
            dcc.Dropdown(
                id="network-config-selector",
                options=[
                    {"label": "TechnoStroy Full", "value": "configs/network/techno_stroy_full.json"},
                    {"label": "Phishing Campaign", "value": "configs/scenarios/phishing_campaign.json"},
                    {"label": "Insider Threat", "value": "configs/scenarios/insider_threat.json"},
                ],
                value="configs/network/techno_stroy_full.json",
                clearable=False,
            ),
            
            # Attacker profile selector
            html.Label("Профиль злоумышленника"),
            dcc.Dropdown(
                id="attacker-profile-selector",
                options=[
                    {"label": "Novice", "value": "configs/attackers/novice.json"},
                    {"label": "Expert", "value": "configs/attackers/expert.json"},
                    {"label": "APT", "value": "configs/attackers/apt.json"},
                    {"label": "Insider", "value": "configs/attackers/insider.json"},
                ],
                value="configs/attackers/expert.json",
                clearable=False,
            ),
            
            # Number of runs slider
            html.Label("Количество запусков"),
            dcc.Slider(
                id="n-runs-slider",
                min=10,
                max=1000,
                step=10,
                value=100,
                marks={10: "10", 100: "100", 500: "500", 1000: "1000"},
            ),
            html.Div(id="n-runs-output", className="slider-output"),
            
            # Random seed input
            html.Label("Начальное значение случайного числа"),
            dcc.Input(
                id="random-seed-input",
                type="number",
                value=42,
                min=0,
                max=999999,
            ),
            
            # Toggles
            html.Div(
                className="toggle-row",
                children=[
                    html.Label("Человеческий фактор"),
                    dcc.Checklist(
                        id="human-factor-toggle",
                        options=[{"label": "", "value": "enabled"}],
                        value=["enabled"],
                    ),
                ],
            ),
            
            html.Div(
                className="toggle-row",
                children=[
                    html.Label("RL Агент"),
                    dcc.Checklist(
                        id="rl-agent-toggle",
                        options=[{"label": "", "value": "enabled"}],
                        value=[],
                    ),
                ],
            ),
            
            # Action buttons
            html.Div(
                className="button-row",
                children=[
                    html.Button(
                        "Запустить моделирование",
                        id="run-simulation-button",
                        n_clicks=0,
                        className="btn-primary",
                    ),
                    html.Button(
                        "Экспортировать результаты",
                        id="export-results-button",
                        n_clicks=0,
                        className="btn-secondary",
                    ),
                ],
            ),
            
            # Progress indicator
            html.Div(
                id="simulation-progress",
                className="progress-indicator",
                children=[],
            ),
        ],
        style={
            "padding": "20px",
            "backgroundColor": "#f8f9fa",
            "borderRadius": "8px",
            "marginBottom": "20px",
        },
    )


def create_metrics_panel() -> html.Div:
    """
    Create the metrics display panel.
    
    Returns:
        Dash HTML div containing the metrics panel
    """
    return html.Div(
        id="metrics-panel",
        className="metrics-panel",
        children=[
            html.H3("Показатели моделирования", className="panel-title"),
            
            # MTTC Card
            html.Div(
                className="metric-card",
                children=[
                    html.H4("Среднее время до компрометации"),
                    html.Div(id="mttc-value", className="metric-value"),
                    html.Div(id="mttc-ci", className="metric-ci"),
                ],
            ),
            
            # Attack Success Rate Card
            html.Div(
                className="metric-card",
                children=[
                    html.H4("Успешность атаки"),
                    html.Div(id="asr-value", className="metric-value"),
                ],
            ),
            
            # Detection Rate Card
            html.Div(
                className="metric-card",
                children=[
                    html.H4("Уровень обнаружения"),
                    html.Div(id="detection-rate-value", className="metric-value"),
                ],
            ),
            
            # Risk Score Gauge
            html.Div(
                className="metric-card",
                children=[
                    html.H4("Оценка риска"),
                    dcc.Graph(id="risk-score-gauge"),
                ],
            ),
            
            # Critical Asset Exposure Card
            html.Div(
                className="metric-card",
                children=[
                    html.H4("Экспозиция критических активов"),
                    html.Div(id="cae-value", className="metric-value"),
                ],
            ),
            
            # Graph containers for visualizations
            html.Div(
                className="visualization-section",
                children=[
                    html.H4("Поток атак"),
                    dcc.Graph(id="attack-flow-sankey"),
                ],
            ),
            
            html.Div(
                className="visualization-section",
                children=[
                    html.H4("Уровни обнаружения"),
                    dcc.Graph(id="detection-layer-sankey"),
                ],
            ),
        ],
        style={
            "padding": "20px",
            "backgroundColor": "#ffffff",
            "borderRadius": "8px",
            "border": "1px solid #dee2e6",
        },
    )


def create_network_graph(network_config: Optional[str] = None) -> dcc.Graph:
    """
    Create an interactive network graph visualization.
    
    Args:
        network_config: Path to network configuration JSON file, or None for default.
                       Supports: "techno_stroy_full", "phishing_campaign", "insider_threat",
                       or full path like "configs/network/techno_stroy_full.json"
        
    Returns:
        Dash Graph component with network visualization
    """
    network_data = _load_network_config(network_config)
    
    # Create node positions using NetworkX layout
    import networkx as nx
    
    G = nx.Graph()
    
    # Add nodes
    nodes = network_data.get("nodes", [])
    for node in nodes:
        G.add_node(node["id"], **node)
    
    # Add edges
    edges = network_data.get("edges", [])
    for edge in edges:
        G.add_edge(edge["source"], edge["target"], **edge)
    
    # Calculate layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    # Prepare edge traces
    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    
    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=1, color="#888"),
        hoverinfo="none",
        mode="lines",
    )
    
    # Prepare node traces by zone
    zone_colors = {
        "USER_SEGMENT": "#4CAF50",
        "SERVER_SEGMENT": "#2196F3",
        "DMZ": "#FF9800",
        "INTERNET": "#9E9E9E",
        "default": "#607D8B",
    }
    
    node_traces = {}
    
    for node_id, (x, y) in pos.items():
        node_data = G.nodes[node_id]
        zone = node_data.get("zone", "default")
        
        if zone not in node_traces:
            node_traces[zone] = {
                "x": [],
                "y": [],
                "text": [],
                "color": zone_colors.get(zone, zone_colors["default"]),
            }
        
        node_traces[zone]["x"].append(x)
        node_traces[zone]["y"].append(y)
        node_traces[zone]["text"].append(
            f"{node_id}<br>Zone: {zone}<br>Type: {node_data.get('type', 'unknown')}"
        )
    
    # Create traces for each zone
    traces = [edge_trace]
    for zone, data in node_traces.items():
        traces.append(
            go.Scatter(
                x=data["x"],
                y=data["y"],
                mode="markers",
                hoverinfo="text",
                text=data["text"],
                marker=dict(
                    size=15,
                    color=data["color"],
                    line=dict(width=2, color="#fff"),
                ),
                name=zone,
            )
        )
    
    # Create figure
    fig = go.Figure(
        data=traces,
        layout=go.Layout(
            title="Топология сети",
            showlegend=True,
            hovermode="closest",
            margin=dict(b=20, l=5, r=5, t=40),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            dragmode="pan",
            height=500,
        ),
    )
    
    return dcc.Graph(
        id="network-graph",
        figure=fig,
        config={
            "scrollZoom": True,
            "displayModeBar": True,
            "modeBarButtonsToRemove": ["lasso2d", "select2d"],
        },
    )


def _load_network_config(network_config: Optional[str]) -> Dict[str, Any]:
    """
    Load network configuration from JSON file or return default.
    
    Args:
        network_config: Path to network JSON file, or short name like "techno_stroy_full"
                       If None or invalid, returns default network with warning.
    
    Returns:
        Network configuration dictionary with standardized keys (id, target)
    """
    import logging
    import json
    import os
    
    logger = logging.getLogger(__name__)
    
    if network_config is None:
        logger.warning("No network config specified, using default network")
        return _get_default_network()
    
    # Map short names to full paths
    name_mapping = {
        "techno_stroy_full": "configs/network/techno_stroy_full.json",
        "phishing_campaign": "configs/scenarios/phishing_campaign.json",
        "insider_threat": "configs/scenarios/insider_threat.json",
    }
    
    # Resolve path
    config_path = name_mapping.get(network_config, network_config)
    
    # If it's not an absolute path and doesn't exist, try relative to project root
    if not os.path.isabs(config_path) and not os.path.exists(config_path):
        # Try configs/network/ prefix
        alt_path = os.path.join("configs", "network", os.path.basename(config_path))
        if os.path.exists(alt_path):
            config_path = alt_path
        else:
            # Try as-is relative path
            if not os.path.exists(config_path):
                logger.warning(f"Network config not found: {config_path}, using default")
                return _get_default_network()
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Extract network data from scenario files that have embedded network
        if "network" in config:
            config = config["network"]
        
        # Standardize node format: convert hostname -> id, add zone and type
        nodes = []
        for node in config.get("nodes", []):
            standardized_node = {
                "id": node.get("hostname", node.get("id", "unknown")),
                "zone": node.get("zone", _infer_zone(node.get("hostname", ""))),
                "type": node.get("type", node.get("operating_system", "unknown").lower()),
            }
            nodes.append(standardized_node)
        
        # Standardize edge format: convert destination -> target
        edges = []
        for edge in config.get("edges", []):
            standardized_edge = {
                "source": edge.get("source", "unknown"),
                "target": edge.get("destination", edge.get("target", "unknown")),
            }
            edges.append(standardized_edge)
        
        logger.info(f"Loaded network config from {config_path}: {len(nodes)} nodes, {len(edges)} edges")
        
        return {"nodes": nodes, "edges": edges}
        
    except (json.JSONDecodeError, IOError) as e:
        logger.warning(f"Failed to load network config {config_path}: {e}, using default")
        return _get_default_network()


def _infer_zone(hostname: str) -> str:
    """
    Infer network zone from hostname.
    
    Args:
        hostname: Node hostname
        
    Returns:
        Zone string (DMZ, SERVER_SEGMENT, USER_SEGMENT, INTERNET, or default)
    """
    hostname_lower = hostname.lower()
    
    if hostname_lower in ("internet", "gateway"):
        return "INTERNET"
    elif hostname_lower.startswith("dmz") or "dmz" in hostname_lower:
        return "DMZ"
    elif any(x in hostname_lower for x in ["server", "dc", "ad-", "database"]):
        return "SERVER_SEGMENT"
    elif any(x in hostname_lower for x in ["ws-", "workstation", "user"]):
        return "USER_SEGMENT"
    else:
        return "default"


def _get_default_network() -> Dict[str, Any]:
    """Get default network configuration for visualization."""
    return {
        "nodes": [
            {"id": "internet", "zone": "INTERNET", "type": "external"},
            {"id": "fw-dmz", "zone": "DMZ", "type": "firewall"},
            {"id": "web-server", "zone": "DMZ", "type": "server"},
            {"id": "mail-server", "zone": "DMZ", "type": "server"},
            {"id": "fw-internal", "zone": "SERVER_SEGMENT", "type": "firewall"},
            {"id": "db-server", "zone": "SERVER_SEGMENT", "type": "database"},
            {"id": "app-server", "zone": "SERVER_SEGMENT", "type": "server"},
            {"id": "file-server", "zone": "SERVER_SEGMENT", "type": "server"},
            {"id": "dc", "zone": "SERVER_SEGMENT", "type": "domain_controller"},
            {"id": "ws-1", "zone": "USER_SEGMENT", "type": "workstation"},
            {"id": "ws-2", "zone": "USER_SEGMENT", "type": "workstation"},
            {"id": "ws-3", "zone": "USER_SEGMENT", "type": "workstation"},
        ],
        "edges": [
            {"source": "internet", "target": "fw-dmz"},
            {"source": "fw-dmz", "target": "web-server"},
            {"source": "fw-dmz", "target": "mail-server"},
            {"source": "web-server", "target": "fw-internal"},
            {"source": "mail-server", "target": "fw-internal"},
            {"source": "fw-internal", "target": "db-server"},
            {"source": "fw-internal", "target": "app-server"},
            {"source": "fw-internal", "target": "file-server"},
            {"source": "fw-internal", "target": "dc"},
            {"source": "dc", "target": "ws-1"},
            {"source": "dc", "target": "ws-2"},
            {"source": "dc", "target": "ws-3"},
            {"source": "ws-1", "target": "app-server"},
            {"source": "ws-2", "target": "file-server"},
            {"source": "ws-3", "target": "db-server"},
        ],
    }


def create_header() -> html.Div:
    """
    Create the dashboard header.
    
    Returns:
        Dash HTML div containing the header
    """
    return html.Div(
        id="header",
        className="header",
        children=[
            html.H1("Панель управления симулятором кибератак"),
            html.P("Интерактивный инструмент моделирования и визуализации"),
        ],
        style={
            "backgroundColor": "#2c3e50",
            "color": "#ffffff",
            "padding": "20px",
            "marginBottom": "20px",
            "borderRadius": "8px",
        },
    )


def create_risk_score_gauge(risk_score: float = 0.0) -> go.Figure:
    """
    Create a gauge chart for risk score visualization.
    
    Args:
        risk_score: Risk score value (0-10)
        
    Returns:
        Plotly figure with gauge chart
    """
    # Clamp value to 0-10
    risk_score = max(0, min(10, risk_score))
    
    # Color based on risk level
    if risk_score < 3:
        color = "#4CAF50"  # Green
    elif risk_score < 6:
        color = "#FF9800"  # Orange
    else:
        color = "#f44336"  # Red
    
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=risk_score,
            domain={"x": [0, 1], "y": [0, 1]},
            gauge={
                "axis": {"range": [None, 10]},
                "bar": {"color": color},
                "steps": [
                    {"range": [0, 3], "color": "#4CAF50"},
                    {"range": [3, 6], "color": "#FF9800"},
                    {"range": [6, 10], "color": "#f44336"},
                ],
                "threshold": {
                    "line": {"color": "red", "width": 4},
                    "thickness": 0.75,
                    "value": risk_score,
                },
            },
            title=dict(text="Уровень риска"),
        )
    )
    
    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    
    return fig


def format_metric_value(value: float, unit: str = "", decimals: int = 2) -> str:
    """
    Format a metric value for display.
    
    Args:
        value: The numeric value
        unit: Unit string (e.g., "s", "%")
        decimals: Number of decimal places
        
    Returns:
        Formatted string
    """
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "N/A"
    
    return f"{value:.{decimals}f}{unit}"


def format_confidence_interval(
    mean: float, ci_low: float, ci_high: float, unit: str = ""
) -> str:
    """
    Format a metric with confidence interval.
    
    Args:
        mean: Mean value
        ci_low: Lower confidence interval bound
        ci_high: Upper confidence interval bound
        unit: Unit string
        
    Returns:
        Formatted string with CI
    """
    return f"{mean:.2f}{unit} (95% CI: [{ci_low:.2f}, {ci_high:.2f}])"


def create_security_config_panel() -> html.Div:
    """
    Create the Security Configuration panel for per-node security parameters.
    
    Returns:
        Dash HTML div containing the security configuration panel
    """
    return html.Div(
        id="security-config-panel",
        className="security-config-panel",
        children=[
            html.H3("Конфигурация безопасности узла", className="panel-title"),
            
            html.Label("Выберите узел"),
            dcc.Dropdown(
                id="security-node-selector",
                options=[],
                value=None,
                clearable=True,
                placeholder="Выберите узел из сети...",
            ),
            
            html.Hr(),
            
            html.Label("Вероятность обнаружения (0.0-1.0)"),
            dcc.Input(
                id="detection-probability-input",
                type="number",
                min=0.0,
                max=1.0,
                step=0.05,
                value=0.5,
            ),
            
            html.Label("Сложность эксплуатации (0.0-1.0)"),
            dcc.Input(
                id="exploitation-difficulty-input",
                type="number",
                min=0.0,
                max=1.0,
                step=0.05,
                value=0.5,
            ),
            
            html.Label("Эффективность защитных механизмов (0.0-1.0)"),
            dcc.Input(
                id="security-effectiveness-input",
                type="number",
                min=0.0,
                max=1.0,
                step=0.05,
                value=0.5,
            ),
            
            html.Label("Статус патча"),
            dcc.Dropdown(
                id="patch-status-dropdown",
                options=[
                    {"label": "Не пропатчен", "value": "not_patched"},
                    {"label": "Частично пропатчен", "value": "partial"},
                    {"label": "Пропатчен", "value": "patched"},
                ],
                value="not_patched",
                clearable=False,
            ),
            
            html.Hr(),
            
            html.Div(
                className="button-row",
                children=[
                    html.Button(
                        "Применить к узлу",
                        id="apply-to-node-button",
                        n_clicks=0,
                        className="btn-primary",
                    ),
                    html.Button(
                        "Применить к симуляции",
                        id="apply-to-simulation-button",
                        n_clicks=0,
                        className="btn-success",
                    ),
                ],
            ),
            
            html.Div(
                className="button-row",
                children=[
                    html.Button(
                        "Сбросить конфигурацию",
                        id="reset-config-button",
                        n_clicks=0,
                        className="btn-danger",
                    ),
                ],
            ),
            
            html.Div(
                className="button-row",
                children=[
                    html.Button(
                        "Сохранить конфигурацию",
                        id="save-config-button",
                        n_clicks=0,
                        className="btn-secondary",
                    ),
                    html.Button(
                        "Загрузить конфигурацию",
                        id="load-config-button",
                        n_clicks=0,
                        className="btn-secondary",
                    ),
                ],
            ),
            
            html.Div(
                id="security-status-message",
                className="status-message",
                children=[],
            ),
            
            html.Div(
                id="simulation-config-applied-indicator",
                className="config-applied-indicator",
                children=[],
                style={"display": "none"},
            ),
            
            html.Hr(),
            
            html.H4("Текущая конфигурация"),
            html.Pre(
                id="current-config-display",
                children="{}",
                style={
                    "backgroundColor": "#f5f5f5",
                    "padding": "10px",
                    "borderRadius": "4px",
                    "maxHeight": "300px",
                    "overflow": "auto",
                },
            ),
        ],
        style={
            "padding": "20px",
            "backgroundColor": "#ffffff",
            "borderRadius": "8px",
            "border": "1px solid #dee2e6",
        },
    )
