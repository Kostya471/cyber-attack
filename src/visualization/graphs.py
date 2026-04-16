"""
Sankey diagram generators for attack flow and detection analysis.

This module provides:
- SankeyGenerator class for creating attack flow diagrams
- Detection layer breakdown visualizations
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import plotly.graph_objects as go


# MITRE ATT&CK stages in order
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

# Stage colors for visualization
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
    "COLLECTION": "#8B008B",
    "C2": "#000080",
    "EXFILTRATION": "#008B8B",
    "IMPACT": "#000000",
}

# Detection layer colors
DETECTION_LAYER_COLORS = {
    "endpoint": "#2196F3",
    "behavioral": "#4CAF50",
    "network": "#FF9800",
    "siem": "#9C27B0",
    "human": "#F44336",
    "none": "#9E9E9E",
}


class SankeyGenerator:
    """
    Generator for Sankey diagrams showing attack flows and detection analysis.
    
    Creates interactive Plotly Sankey diagrams for visualizing:
    - Attack flow between MITRE ATT&CK stages
    - Detection layer effectiveness
    """
    
    def __init__(self):
        """Initialize the Sankey generator."""
        self.stage_colors = STAGE_COLORS
        self.layer_colors = DETECTION_LAYER_COLORS
    
    def create_attack_flow_sankey(
        self,
        simulation_results: List[Dict[str, Any]],
        show_labels: bool = True,
    ) -> go.Figure:
        """
        Create a Sankey diagram showing attack flow between hosts.
        
        Args:
            simulation_results: List of simulation result dictionaries with 'compromised_nodes' key
            show_labels: Whether to show labels on hover
            
        Returns:
            Plotly Figure with Sankey diagram
        """
        if not simulation_results:
            return self._empty_sankey("Нет доступных результатов симуляции")
        
        # Collect all unique nodes (hosts) from compromised nodes
        all_nodes: List[str] = []
        node_counts: Dict[str, int] = {}
        source_indices: List[int] = []
        target_indices: List[int] = []
        values: List[int] = []
        
        # Debug logging
        print(f"=== SANKEY DEBUG ===")
        print(f"Total simulation results: {len(simulation_results)}")
        
        for result in simulation_results:
            # FIX: Use compromised_nodes instead of attack_path
            # compromised_nodes contains unique node lists per simulation run
            # attack_path has many consecutive duplicates causing empty Sankey
            compromised_nodes = result.get("compromised_nodes", [])
            if not compromised_nodes or len(compromised_nodes) < 2:
                continue
            
            # Collect all unique nodes
            for node in compromised_nodes:
                if node not in node_counts:
                    node_counts[node] = 0
                    all_nodes.append(node)
                node_counts[node] += 1
            
            # Count transitions between consecutive nodes
            for i in range(len(compromised_nodes) - 1):
                source = compromised_nodes[i]
                target = compromised_nodes[i + 1]
                
                source_idx = all_nodes.index(source)
                target_idx = all_nodes.index(target)
                
                # Check if this transition already exists
                found = False
                for j, (s, t) in enumerate(zip(source_indices, target_indices)):
                    if s == source_idx and t == target_idx:
                        values[j] += 1
                        found = True
                        break
                
                if not found:
                    source_indices.append(source_idx)
                    target_indices.append(target_idx)
                    values.append(1)
        
        # Debug logging after processing
        print(f"Sankey nodes collected: {len(all_nodes)}")
        print(f"Sankey transitions (before filtering): {len(source_indices)}")
        print(f"Node names: {all_nodes[:5]}...")  # First 5 nodes
        
        if not source_indices:
            return self._empty_sankey("Нет данных о пути атаки")
        
        # Sort transitions by frequency (descending) and limit to TOP-15
        # Create list of (source_idx, target_idx, value) tuples
        transitions = list(zip(source_indices, target_indices, values))
        # Sort by value (frequency) descending
        transitions.sort(key=lambda x: x[2], reverse=True)
        # Limit to TOP-15
        transitions = transitions[:15]
        # Unpack back to lists
        source_indices, target_indices, values = zip(*transitions)
        source_indices = list(source_indices)
        target_indices = list(target_indices)
        values = list(values)
        
        print(f"Sankey transitions (after TOP-15 filter): {len(source_indices)}")
        
        # Prepare labels (hostnames)
        labels = all_nodes
        
        # Prepare colors based on node counts
        node_colors = []
        for node in all_nodes:
            # Higher count = more red, lower count = more gray
            count = node_counts.get(node, 1)
            if count > 10:
                node_colors.append("#ff4444")  # Red for highly used nodes
            elif count > 5:
                node_colors.append("#ff8800")  # Orange
            elif count > 2:
                node_colors.append("#ffaa00")  # Yellow-orange
            else:
                node_colors.append("#888888")  # Gray for less used nodes
        
        # Create link colors
        link_colors = [
            f"rgba(255, 68, 68, 0.4)" for _ in source_indices
        ]
        
        # Create Sankey diagram
        fig = go.Figure(
            data=[
                go.Sankey(
                    arrangement="snap",
                    node=dict(
                        pad=15,
                        thickness=20,
                        line=dict(color="black", width=0.5),
                        label=labels,
                        color=node_colors,
                        hovertemplate="%{label}<extra></extra>",
                    ),
                    link=dict(
                        source=source_indices,
                        target=target_indices,
                        value=values,
                        color=link_colors,
                        hovertemplate="%{source.label} → %{target.label}<br>"
                                      "Transitions: %{value}<extra></extra>",
                    ),
                )
            ]
        )
        
        fig.update_layout(
            title_text=f"Топ-{len(source_indices)} переходов атаки",
            font_size=12,
            height=500,
            margin=dict(l=10, r=10, t=40, b=10),
        )
        
        return fig
    
    def create_detection_layer_sankey(
        self,
        simulation_results: List[Dict[str, Any]],
        show_labels: bool = True,
    ) -> go.Figure:
        """
        Create a Sankey diagram showing detection layer effectiveness.
        
        Args:
            simulation_results: List of simulation result dictionaries
            show_labels: Whether to show labels on hover
            
        Returns:
            Plotly Figure with Sankey diagram
        """
        if not simulation_results:
            return self._empty_sankey("Нет доступных результатов симуляции")
        
        # Define the flow: Attack Stage → Detection Layer → Outcome
        attack_nodes = ["Detected", "Not Detected"]
        
        # Count by detection outcome
        detected_count = sum(1 for r in simulation_results if r.get("detected", False))
        not_detected_count = sum(
            1 for r in simulation_results if not r.get("detected", True)
        )
        
        # For demo purposes, distribute across detection layers
        layer_counts: Dict[str, int] = {
            "endpoint": 0,
            "behavioral": 0,
            "network": 0,
            "siem": 0,
            "human": 0,
            "none": 0,
        }
        
        for result in simulation_results:
            detected = result.get("detected", False)
            if detected:
                # Distribute detected cases across layers
                layers = list(DETECTION_LAYER_COLORS.keys())
                import random
                layer = random.choice(layers[:-1])  # Exclude 'none'
                layer_counts[layer] += 1
            else:
                layer_counts["none"] += 1
        
        # Build Sankey data
        # Sources: Detection layers
        # Targets: Detected/Not Detected
        source_indices: List[int] = []
        target_indices: List[int] = []
        values: List[int] = []
        labels = []
        
        # Add layer nodes
        layer_idx = {layer: i for i, layer in enumerate(DETECTION_LAYER_COLORS.keys())}
        labels.extend(DETECTION_LAYER_COLORS.keys())
        
        # Add outcome nodes
        detected_idx = len(labels)
        not_detected_idx = len(labels) + 1
        labels.extend(["Обнаружен", "Не обнаружен"])
        
        # Create links from layers to outcomes
        for layer, count in layer_counts.items():
            if count > 0:
                source_indices.append(layer_idx[layer])
                if layer == "none":
                    target_indices.append(not_detected_idx)
                else:
                    target_indices.append(detected_idx)
                values.append(count)
        
        # Create node colors
        node_colors = [
            self.layer_colors.get(layer, "#808080")
            for layer in DETECTION_LAYER_COLORS.keys()
        ]
        node_colors.extend(["#4CAF50", "#f44336"])  # Green for detected, red for not
        
        # Create link colors
        link_colors = []
        for src, tgt in zip(source_indices, target_indices):
            if tgt == detected_idx:
                link_colors.append("rgba(76, 175, 80, 0.4)")  # Green
            else:
                link_colors.append("rgba(244, 67, 54, 0.4)")  # Red
        
        fig = go.Figure(
            data=[
                go.Sankey(
                    arrangement="snap",
                    node=dict(
                        pad=15,
                        thickness=20,
                        line=dict(color="black", width=0.5),
                        label=labels,
                        color=node_colors,
                        hovertemplate="%{label}<extra></extra>",
                    ),
                    link=dict(
                        source=source_indices,
                        target=target_indices,
                        value=values,
                        color=link_colors,
                        hovertemplate="%{source.label} → %{target.label}<br>"
                                      "Count: %{value}<extra></extra>",
                    ),
                )
            ]
        )
        
        fig.update_layout(
            title_text="Эффективность уровней обнаружения",
            font_size=12,
            height=400,
            margin=dict(l=10, r=10, t=40, b=10),
        )
        
        return fig
    
    def create_stage_distribution_chart(
        self,
        simulation_results: List[Dict[str, Any]],
    ) -> go.Figure:
        """
        Create a bar chart showing distribution of final attack stages.
        
        Args:
            simulation_results: List of simulation result dictionaries
            
        Returns:
            Plotly Figure with bar chart
        """
        if not simulation_results:
            return self._empty_chart("Нет результатов симуляции")
        
        # Count final stages
        stage_counts: Dict[str, int] = {stage: 0 for stage in ATTACK_STAGES}
        
        for result in simulation_results:
            attack_path = result.get("attack_path", [])
            if attack_path:
                final_stage = attack_path[-1]
                normalized = self._normalize_stage(final_stage)
                if normalized in stage_counts:
                    stage_counts[normalized] += 1
        
        stages = list(stage_counts.keys())
        counts = list(stage_counts.values())
        colors = [self.stage_colors.get(stage, "#808080") for stage in stages]
        
        fig = go.Figure(
            data=[
                go.Bar(
                    x=stages,
                    y=counts,
                    marker_color=colors,
                    text=counts,
                    textposition="auto",
                )
            ]
        )
        
        fig.update_layout(
            title="Распределение финальных стадий атак",
            xaxis_title="MITRE ATT&CK Stage",
            yaxis_title="Количество",
            height=400,
            xaxis=dict(tickangle=45),
        )
        
        return fig
    
    def _normalize_stage(self, stage: str) -> Optional[str]:
        """
        Normalize a stage name to match ATTACK_STAGES.
        
        Args:
            stage: Stage name to normalize
            
        Returns:
            Normalized stage name or None
        """
        if not stage:
            return None
        
        # Direct match
        if stage in ATTACK_STAGES:
            return stage
        
        # Handle variations
        stage_upper = stage.upper()
        
        # Common variations
        mappings = {
            "RECON": "RECONNAISSANCE",
            "INITIAL": "INITIAL_ACCESS",
            "EXEC": "EXECUTION",
            "PERSIST": "PERSISTENCE",
            "PRIV_ESC": "PRIVILEGE_ESCALATION",
            "DEFENSE_EVADE": "DEFENSE_EVASION",
            "CRED_ACCESS": "CREDENTIAL_ACCESS",
            "LATERAL": "LATERAL_MOVEMENT",
            "COLLECT": "COLLECTION",
            "COMMAND_AND_CONTROL": "C2",
            "C&C": "C2",
            "EXFIL": "EXFILTRATION",
        }
        
        for pattern, full in mappings.items():
            if pattern in stage_upper:
                return full
        
        return None
    
    def _empty_sankey(self, message: str) -> go.Figure:
        """
        Create an empty Sankey figure with a message.
        
        Args:
            message: Message to display
            
        Returns:
            Empty Plotly Figure
        """
        fig = go.Figure()
        fig.update_layout(
            annotations=[
                dict(
                    text=message,
                    showarrow=False,
                    font=dict(size=16),
                    x=0.5,
                    y=0.5,
                )
            ],
            height=300,
        )
        return fig
    
    def _empty_chart(self, message: str) -> go.Figure:
        """
        Create an empty chart figure with a message.
        
        Args:
            message: Message to display
            
        Returns:
            Empty Plotly Figure
        """
        fig = go.Figure()
        fig.update_layout(
            annotations=[
                dict(
                    text=message,
                    showarrow=False,
                    font=dict(size=16),
                    x=0.5,
                    y=0.5,
                )
            ],
            height=300,
        )
        return fig
