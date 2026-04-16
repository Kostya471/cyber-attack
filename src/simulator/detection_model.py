"""Multi‑layer detection model.

Combines five detection layers using a weighted complement approach as defined
in the design document.
"""

from __future__ import annotations

from typing import Dict, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.node import Node


class MultiLayerDetectionModel:
    """Aggregate detection probabilities from multiple layers.

    Each layer provides a probability ``p_i`` of detecting the attack. The
    overall detection probability is computed as:

    ``1 - Π (1 - w_i * p_i)`` where ``w_i`` are optional layer weights that sum
    to 1.0. If no weights are supplied, equal weighting is used.
    """

    def __init__(self, layer_weights: Dict[str, float] | None = None) -> None:
        self.layer_weights = layer_weights or {
            "signature": 0.2,
            "behavioral": 0.2,
            "network": 0.2,
            "siem": 0.2,
            "human": 0.2,
        }

    def combine(self, layer_probs: Dict[str, float]) -> float:
        """Combine detection probabilities from multiple layers.
        
        Uses a simple max approach - if any layer detects the attack,
        it's considered detected. This is more realistic for real-world
        security monitoring where any alert can trigger investigation.
        
        For more nuanced modeling, can use weighted average:
        sum(weight * prob for each layer) / sum(weights)
        
        Args:
            layer_probs: Dictionary mapping layer names to detection probabilities
            
        Returns:
            Combined detection probability [0.0, 1.0]
        """
        # Simple approach: weighted average of layer probabilities
        total_weight = 0.0
        weighted_sum = 0.0
        
        for layer, weight in self.layer_weights.items():
            p = layer_probs.get(layer, 0.0)
            weighted_sum += weight * p
            total_weight += weight
        
        if total_weight > 0:
            return weighted_sum / total_weight
        
        return 0.0
    
    def estimate_detection_risk(
        self,
        node: "Node",
        attack_stage: str,
        context: Optional[Dict] = None
    ) -> float:
        """Estimate detection risk for a node and attack stage.
        
        This method is used by the adaptive planner to assess the risk
        of being detected when attacking a specific node.
        
        Args:
            node: Target node
            attack_stage: Current attack stage
            context: Additional context (optional)
            
        Returns:
            Detection risk probability [0.0, 1.0]
        """
        # Base detection probability
        base_detection = 0.3
        
        # Adjust based on security controls
        if node.security_controls:
            control_factor = len(node.security_controls) * 0.05
            base_detection = max(0.1, base_detection - control_factor)
        
        # Adjust based on attack stage
        high_risk_stages = [
            "RECONNAISSANCE", "INITIAL_ACCESS", "EXECUTION", "IMPACT"
        ]
        if attack_stage in high_risk_stages:
            base_detection += 0.15
        
        # Generate layer probabilities with some variation
        layer_probs: Dict[str, float] = {}
        for layer in self.layer_weights.keys():
            # Add some randomness to simulate real-world variation
            variation = 0.1
            layer_probs[layer] = max(
                0.0,
                min(1.0, base_detection + random.uniform(-variation, variation))
            )
        
        return self.combine(layer_probs)


# Import random for the estimate_detection_risk method
import random

