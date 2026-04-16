"""
Attack animation generator for visualizing attack paths over time.

This module provides:
- AttackAnimator class for creating HTML5 animations
- MITRE ATT&CK stage color coding
- Playback controls
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import networkx as nx
import numpy as np
import plotly.graph_objects as go


# MITRE ATT&CK stages and their colors
ATTACK_STAGES = [
    "RECONNAISSANCE",
    "RESOURCE_DEVELOPMENT",
    "INITIAL_ACCESS",
    "EXECUTION",
    "PERSISTENCE",
    "PRIVILEGE_ESCALATION",
    "DEFENSE_EVASION",
    "CREDENTIAL_ACCESS",
    "DISCOVERY",
    "LATERAL_MOVEMENT",
    "COLLECTION",
    "C2",
    "EXFILTRATION",
    "IMPACT",
]

# Stage colors (from spec)
STAGE_COLORS = {
    "RECONNAISSANCE": "#808080",
    "RESOURCE_DEVELOPMENT": "#A9A9A9",
    "INITIAL_ACCESS": "#FFD700",
    "EXECUTION": "#FFA500",
    "PERSISTENCE": "#FF6347",
    "PRIVILEGE_ESCALATION": "#DC143C",
    "DEFENSE_EVASION": "#8B0000",
    "CREDENTIAL_ACCESS": "#9400D3",
    "DISCOVERY": "#4B0082",
    "LATERAL_MOVEMENT": "#9370DB",
    "COLLECTION": "#4B0082",
    "C2": "#000080",
    "EXFILTRATION": "#8B0000",
    "IMPACT": "#000000",
}

# Node states
STATE_COLORS = {
    "safe": "#4CAF50",      # Green
    "compromised": "#f44336",  # Red
    "active": "#FF9800",     # Orange
    "detected": "#9C27B0",   # Purple
}

# Zone colors
ZONE_COLORS = {
    "INTERNET": "#9E9E9E",
    "DMZ": "#FF9800",
    "SERVER_SEGMENT": "#2196F3",
    "USER_SEGMENT": "#4CAF50",
    "default": "#607D8B",
}


class AttackAnimator:
    """
    Generator for animated attack path visualizations.
    
    Creates HTML5 animations showing attack progression through
    a network with color-coded MITRE ATT&CK stages.
    """
    
    # Frame limits for memory optimization
    MAX_CLI_FRAMES = 20
    MAX_DASHBOARD_FRAMES = 15
    MAX_FRAME_SIZE_BYTES = 10 * 1024  # 10KB per frame
    MAX_TOTAL_ANIMATION_SIZE = 500 * 1024  # 500KB total
    
    def __init__(
        self,
        fps: int = 2,
        show_stages: bool = True,
        figsize: Tuple[int, int] = (800, 600),
    ):
        """
        Initialize the attack animator.
        
        Args:
            fps: Frames per second for animation
            show_stages: Whether to show stage labels
            figsize: Figure size in pixels
        """
        self.fps = fps
        self.show_stages = show_stages
        self.figsize = figsize
        self.stage_colors = STAGE_COLORS
        self.state_colors = STATE_COLORS
        self.zone_colors = ZONE_COLORS
    
    def create_animation(
        self,
        network_data: Dict[str, Any],
        simulation_results: List[Dict[str, Any]],
        output_path: str = "attack_animation.html",
        title: str = "Attack Progression Animation",
    ) -> str:
        """
        Create an animated visualization of attack paths.
        
        Args:
            network_data: Network configuration with nodes and edges
            simulation_results: List of simulation results with attack paths
            output_path: Path to save the HTML animation
            title: Animation title
            
        Returns:
            Path to the generated animation file
        """
        # Build NetworkX graph
        G = self._build_network_graph(network_data)
        
        # Calculate layout
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
        
        # Generate animation frames
        frames = self._generate_frames(G, pos, simulation_results)
        
        # Create the animated figure
        fig = self._create_animated_figure(G, pos, frames, title)
        
        # Save to HTML
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.write_html(
            output_path,
            include_plotlyjs="cdn",
            full_html=True,
            auto_play=False,
        )
        
        return str(output_path)
    
    def _build_network_graph(self, network_data: Dict[str, Any]) -> nx.Graph:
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
            # Support both old format (id) and new format (hostname)
            node_id = node.get("id") or node.get("hostname", "unknown")
            G.add_node(
                node_id,
                zone=node.get("zone", "default"),
                node_type=node.get("type", node.get("operating_system", "unknown")),
            )
        
        # Add edges
        for edge in network_data.get("edges", []):
            # Support both old format (target) and new format (destination)
            dest = edge.get("target") or edge.get("destination", "")
            G.add_edge(edge["source"], dest)
        
        return G
    
    def _extract_attack_path(self, simulation_results: List[Dict[str, Any]]) -> List[List[str]]:
        """
        Extract attack paths from simulation results.
        
        Args:
            simulation_results: List of simulation result dictionaries
            
        Returns:
            List of attack paths (each path is a list of node IDs)
        """
        paths = []
        for result in simulation_results:
            # Get attack path from result - attack_path contains node IDs
            path = result.get("attack_path", [])
            if path:
                paths.append(path)
        return paths

    def _generate_frames(
        self,
        G: nx.Graph,
        pos: Dict[str, Tuple[float, float]],
        simulation_results: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Generate animation frames from simulation results.
        
        Memory-optimized: limits frames and stores minimal data per frame.
        
        Args:
            G: NetworkX graph
            pos: Node positions
            simulation_results: Simulation results
            
        Returns:
            List of frame data dictionaries
        """
        frames = []
        
        # Extract attack paths from simulation results
        all_paths = self._extract_attack_path(simulation_results)
        
        if not all_paths:
            # No attack paths - create a single frame with all nodes safe
            frame_data = {
                "time": 0,
                "compromised_nodes": [],
                "newly_compromised": [],
                "attack_edge": None,
                "mitre_stage": None,
            }
            frames.append(frame_data)
            return frames
        
        # Use the first successful attack path as the primary animation
        # Deduplicate consecutive identical nodes
        primary_path = all_paths[0]
        deduped_path = []
        for node in primary_path:
            if not deduped_path or deduped_path[-1] != node:
                deduped_path.append(node)
        
        # Calculate frame step to limit total frames to MAX_CLI_FRAMES
        path_length = len(deduped_path)
        if path_length > self.MAX_CLI_FRAMES:
            frame_step = max(1, path_length // self.MAX_CLI_FRAMES)
        else:
            frame_step = 1
        
        # Create frames with progressive compromise
        frame_index = 0
        for i in range(0, path_length, frame_step):
            if len(frames) >= self.MAX_CLI_FRAMES:
                break
            
            # Get nodes compromised up to this point (inclusive)
            current_compromised = set(deduped_path[:i + 1])
            
            # Calculate newly compromised nodes (for memory efficiency)
            prev_compromised = set(deduped_path[:i]) if i > 0 else set()
            newly_compromised = list(current_compromised - prev_compromised)
            
            # Determine current attack edge (from previous node to current)
            attack_edge = None
            if i > 0:
                attack_edge = (deduped_path[i - 1], deduped_path[i])
            
            # Determine MITRE stage based on attack progress
            mitre_stage = self._get_mitre_stage_for_step(i, path_length)
            
            frame_data = {
                "time": frame_index,
                "frame_number": frame_index,
                "compromised_nodes": list(current_compromised),
                "newly_compromised": newly_compromised,
                "current_node": deduped_path[i] if i < path_length else None,
                "attack_edge": attack_edge,
                "mitre_stage": mitre_stage,
                "total_nodes": len(G.nodes()),
            }
            frames.append(frame_data)
            frame_index += 1
        
        # Memory safety check
        estimated_size = len(frames) * self.MAX_FRAME_SIZE_BYTES
        if estimated_size > self.MAX_TOTAL_ANIMATION_SIZE:
            print(f"WARNING: Large animation data ({estimated_size / 1024:.1f}KB), "
                  f"consider reducing frame count")
        
        return frames
    
    def _get_node_colors(
        self,
        G: nx.Graph,
        compromised_nodes: set,
    ) -> Dict[str, str]:
        """
        Get node colors based on compromise status.
        
        Args:
            G: Network graph
            compromised_nodes: Set of compromised node IDs
            
        Returns:
            Dictionary mapping node ID to color
        """
        colors = {}
        for node in G.nodes():
            if node in compromised_nodes:
                # Compromised nodes are red (#ff4444 as per spec)
                colors[node] = "#ff4444"
            else:
                # Safe nodes are green (#44ff44 as per spec)
                zone = G.nodes[node].get("zone", "default")
                if zone == "USER_SEGMENT":
                    colors[node] = "#44ff44"
                elif zone == "SERVER_SEGMENT":
                    colors[node] = "#44ff44"
                elif zone == "DMZ":
                    colors[node] = "#44ff44"
                elif zone == "INTERNET":
                    colors[node] = "#888888"
                else:
                    colors[node] = "#44ff44"
        return colors

    def _get_mitre_stage_for_step(self, step: int, total_steps: int) -> Optional[str]:
        """
        Get MITRE ATT&CK stage for a given animation step.
        
        Args:
            step: Current step in the animation (0-indexed)
            total_steps: Total number of steps in the attack path
            
        Returns:
            MITRE ATT&CK stage name or None
        """
        if total_steps == 0:
            return None
        
        # Map step to MITRE stage based on attack progress
        # This provides a reasonable progression through MITRE stages
        progress = step / total_steps
        
        if progress < 0.07:
            return "RECONNAISSANCE"
        elif progress < 0.14:
            return "RESOURCE_DEVELOPMENT"
        elif progress < 0.21:
            return "INITIAL_ACCESS"
        elif progress < 0.28:
            return "EXECUTION"
        elif progress < 0.35:
            return "PERSISTENCE"
        elif progress < 0.42:
            return "PRIVILEGE_ESCALATION"
        elif progress < 0.49:
            return "DEFENSE_EVASION"
        elif progress < 0.56:
            return "CREDENTIAL_ACCESS"
        elif progress < 0.63:
            return "DISCOVERY"
        elif progress < 0.70:
            return "LATERAL_MOVEMENT"
        elif progress < 0.77:
            return "COLLECTION"
        elif progress < 0.84:
            return "C2"
        elif progress < 0.91:
            return "EXFILTRATION"
        else:
            return "IMPACT"
    
    def _create_animated_figure(
        self,
        G: nx.Graph,
        pos: Dict[str, Tuple[float, float]],
        frames: List[Dict[str, Any]],
        title: str,
    ) -> go.Figure:
        """
        Create an animated Plotly figure.
        
        Args:
            G: Network graph
            pos: Node positions
            frames: Animation frames
            title: Animation title
            
        Returns:
            Plotly Figure with animation
        """
        # Prepare edge traces
        edge_x, edge_y = [], []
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
            name="Edges",
        )
        
        # Prepare initial node data
        initial_compromised = frames[0]["compromised_nodes"] if frames else []
        node_x, node_y, node_text, node_color = [], [], [], []
        
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            zone = G.nodes[node].get("zone", "unknown")
            node_type = G.nodes[node].get("node_type", "unknown")
            status = "COMPROMISED" if node in initial_compromised else "SAFE"
            node_text.append(
                f"<b>{node}</b><br>Zone: {zone}<br>Type: {node_type}<br>Status: {status}"
            )
            # Use #ff4444 for compromised, #44ff44 for safe
            if node in initial_compromised:
                node_color.append("#ff4444")
            else:
                node_color.append("#44ff44")
        
        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers",
            hoverinfo="text",
            text=node_text,
            marker=dict(
                size=20,
                color=node_color,
                line=dict(width=2, color="#fff"),
            ),
            name="Nodes",
        )
        
        # Get MITRE stage for initial frame
        initial_mitre = frames[0].get("mitre_stage") if frames else None
        title_with_stage = title
        if initial_mitre:
            title_with_stage = f"{title}<br><span style='font-size:12px;color:#888;'>MITRE ATT&CK: {initial_mitre}</span>"
        
        # Create figure with initial data
        fig = go.Figure(
            data=[edge_trace, node_trace],
            layout=go.Layout(
                title=dict(text=title_with_stage, font=dict(size=16), x=0.5),
                showlegend=True,
                hovermode="closest",
                margin=dict(b=20, l=5, r=5, t=40),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                dragmode="pan",
                width=self.figsize[0],
                height=self.figsize[1],
                updatemenus=[
                    dict(
                        type="buttons",
                        showactive=False,
                        y=1.02,
                        x=0.17,
                        xanchor="right",
                        buttons=[
                            dict(
                                label="▶ Play",
                                method="animate",
                                args=[
                                    None,
                                    {
                                        "frame": {"duration": 1000 // self.fps, "redraw": True},
                                        "fromcurrent": True,
                                        "transition": {"duration": 300},
                                    },
                                ],
                            ),
                            dict(
                                label="⏸ Pause",
                                method="animate",
                                args=[
                                    [None],
                                    {
                                        "frame": {"duration": 0, "redraw": False},
                                        "mode": "immediate",
                                        "transition": {"duration": 0},
                                    },
                                ],
                            ),
                        ],
                    )
                ],
                sliders=[
                    {
                        "active": 0,
                        "yanchor": "top",
                        "xanchor": "left",
                        "currentvalue": {
                            "font": {"size": 16},
                            "prefix": "Frame: ",
                            "visible": True,
                            "xanchor": "right",
                        },
                        "transition": {"duration": 300, "easing": "cubic-in-out"},
                        "pad": {"b": 10, "t": 50},
                        "len": 0.9,
                        "x": 0.1,
                        "y": 0,
                        "steps": self._create_slider_steps(G, pos, frames),
                    }
                ],
            ),
            frames=[
                self._create_frame(G, pos, frame, i)
                for i, frame in enumerate(frames)
            ],
        )
        
        return fig
    
    def _create_frame(
        self,
        G: nx.Graph,
        pos: Dict[str, Tuple[float, float]],
        frame_data: Dict[str, Any],
        frame_index: int,
    ) -> go.Frame:
        """
        Create a single animation frame.
        
        Args:
            G: Network graph
            pos: Node positions
            frame_data: Frame data with compromised_nodes, attack_edge, mitre_stage
            frame_index: Frame index
            
        Returns:
            Plotly Frame
        """
        compromised = set(frame_data["compromised_nodes"])
        attack_edge = frame_data.get("attack_edge")
        
        # Prepare all edges
        edge_x, edge_y = [], []
        edge_colors = []
        
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            # Check if this edge is the current attack edge
            if attack_edge and ((edge[0] == attack_edge[0] and edge[1] == attack_edge[1]) or
                               (edge[0] == attack_edge[1] and edge[1] == attack_edge[0])):
                # Highlight the attack edge in red
                edge_x.extend([x0, x1, None])
                edge_y.extend([y0, y1, None])
                edge_colors.append("#ff4444")
            else:
                edge_x.extend([x0, x1, None])
                edge_y.extend([y0, y1, None])
                edge_colors.append("#888")
        
        # Create edge trace with individual colors
        edge_trace = go.Scatter(
            x=edge_x,
            y=edge_y,
            line=dict(width=1, color="#888"),
            hoverinfo="none",
            mode="lines",
            name="Edges",
        )
        
        # Prepare node data
        node_x, node_y, node_text, node_color = [], [], [], []
        
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            zone = G.nodes[node].get("zone", "unknown")
            node_type = G.nodes[node].get("node_type", "unknown")
            status = "COMPROMISED" if node in compromised else "SAFE"
            node_text.append(
                f"<b>{node}</b><br>Zone: {zone}<br>Type: {node_type}<br>Status: {status}"
            )
            # Use #ff4444 for compromised, #44ff44 for safe
            if node in compromised:
                node_color.append("#ff4444")
            else:
                node_color.append("#44ff44")
        
        # Create node trace
        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers",
            hoverinfo="text",
            text=node_text,
            marker=dict(
                size=20,
                color=node_color,
                line=dict(width=2, color="#fff"),
            ),
            name="Nodes",
        )
        
        return go.Frame(
            data=[edge_trace, node_trace],
            name=str(frame_index),
        )
    
    def _create_slider_steps(
        self,
        G: nx.Graph,
        pos: Dict[str, Tuple[float, float]],
        frames: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Create slider steps for animation control.
        
        Args:
            G: Network graph
            pos: Node positions
            frames: Animation frames
            
        Returns:
            List of slider step dictionaries
        """
        steps = []
        
        for i, frame in enumerate(frames):
            # Get MITRE stage for this frame if available
            mitre_stage = frame.get("mitre_stage", "")
            
            step = {
                "args": [
                    [str(i)],
                    {
                        "frame": {"duration": 0, "redraw": True},
                        "mode": "immediate",
                    },
                ],
                "label": str(i),
                "method": "animate",
            }
            steps.append(step)
        
        return steps
    
    def create_static_snapshot(
        self,
        network_data: Dict[str, Any],
        compromised_nodes: List[str],
        output_path: Optional[str] = None,
        title: str = "Attack Snapshot",
    ) -> go.Figure:
        """
        Create a static snapshot of the network with compromised nodes highlighted.
        
        Args:
            network_data: Network configuration
            compromised_nodes: List of compromised node IDs
            output_path: Optional path to save the figure
            title: Figure title
            
        Returns:
            Plotly Figure
        """
        G = self._build_network_graph(network_data)
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
        
        compromised_set = set(compromised_nodes)
        
        # Edge trace
        edge_x, edge_y = [], []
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
        
        # Node trace
        node_x, node_y, node_text, node_color, node_sizes = [], [], [], [], []
        
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            zone = G.nodes[node].get("zone", "unknown")
            node_type = G.nodes[node].get("node_type", "unknown")
            is_compromised = node in compromised_set
            status = "COMPROMISED" if is_compromised else "SAFE"
            node_text.append(
                f"<b>{node}</b><br>Zone: {zone}<br>Type: {node_type}<br>Status: {status}"
            )
            # Use #ff4444 for compromised, #44ff44 for safe
            node_color.append("#ff4444" if is_compromised else "#44ff44")
            node_sizes.append(30 if is_compromised else 15)
        
        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers",
            hoverinfo="text",
            text=node_text,
            marker=dict(
                size=node_sizes,
                color=node_color,
                line=dict(width=2, color="#fff"),
            ),
        )
        
        fig = go.Figure(
            data=[edge_trace, node_trace],
            layout=go.Layout(
                title=title,
                showlegend=True,
                hovermode="closest",
                margin=dict(b=20, l=5, r=5, t=40),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                dragmode="pan",
                width=self.figsize[0],
                height=self.figsize[1],
            ),
        )
        
        if output_path:
            fig.write_html(output_path)
        
        return fig
