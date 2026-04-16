"""
CyberAttackEnv - Gymnasium environment for RL-based cyber attack simulation.

This environment provides:
- 72-dimensional continuous state space
- Dict action space with stage/technique/target/stealth
- Multi-component reward function
- Action masking for valid action filtering
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from src.simulator.attack_state import AttackState, AttackAction, AttackAttempt
from src.simulator.stages import AttackStage, AttackStageGraph
from src.models.network import Network
from src.models.node import Node
from src.simulator.engine import SimulationEngine
from src.simulator.exploitation_probability import ExploitationProbabilityCalculator
from src.simulator.detection_model import MultiLayerDetectionModel


class CyberAttackEnv(gym.Env):
    """
    Gymnasium environment for cyber attack simulation with RL agent.
    
    State Space (72 dimensions):
    - 14 one-hot: current_stage
    - 24 binary: compromised_nodes
    - 24 one-hot: attacker_position
    - 5 float: detection_history
    - 1 normalized: time_elapsed
    - 1 normalized: remaining_budget
    - 3 binary: critical_asset_status
    
    Action Space (Dict):
    - stage: Discrete(14)
    - technique: Discrete(90)
    - target: Discrete(24)
    - stealth: Discrete(2)
    """
    
    metadata = {"render_modes": ["ansi", "human"]}
    
    # Reward weights from design
    REWARD_STAGE_PROGRESS = 0.3
    REWARD_SUCCESS = 0.25
    REWARD_STEALTH = 0.2
    REWARD_TIME_PENALTY = 0.15
    REWARD_DETECTION_PENALTY = 0.1
    REWARD_CLIP = 5.0
    IMPACT_BONUS = 10.0
    MAX_STEPS = 100
    
    def __init__(
        self,
        network: Optional[Network] = None,
        max_steps: int = MAX_STEPS,
        render_mode: str = "ansi",
    ):
        """
        Initialize the cyber attack environment.
        
        Args:
            network: Network configuration for simulation
            max_steps: Maximum steps per episode
            render_mode: Render mode ('ansi' or 'human')
        """
        super().__init__()
        
        self.network = network
        self.max_steps = max_steps
        self.render_mode = render_mode
        
        # Initialize components
        self.stage_graph = AttackStageGraph()
        self.exploitation_prob = ExploitationProbabilityCalculator()
        self.detection_model = MultiLayerDetectionModel()
        
        # State tracking
        self.current_step = 0
        self.attack_state: Optional[AttackState] = None
        self.episode_reward = 0.0
        self.detection_history = np.zeros(5, dtype=np.float32)
        
        # Define observation space (72-dimensional)
        self.observation_space = spaces.Box(
            low=0.0, high=1.0, shape=(72,), dtype=np.float32
        )
        
        # Define action space using MultiDiscrete for stable-baselines3 compatibility
        # MultiDiscrete: [stage, technique, target, stealth]
        self.action_space = spaces.MultiDiscrete([
            14,  # 14 attack stages
            90,  # MITRE techniques
            24,  # max 24 nodes
            2,   # high/low stealth
        ])
        
        # Keep Dict space for reference and backward compatibility
        self._dict_action_space = spaces.Dict({
            "stage": spaces.Discrete(14),
            "technique": spaces.Discrete(90),
            "target": spaces.Discrete(24),
            "stealth": spaces.Discrete(2),
        })
        
        # Create default network if not provided
        if self.network is None:
            self.network = self._create_default_network()
    
    def _create_default_network(self) -> Network:
        """Create a default network for training."""
        nodes = []
        for i in range(24):
            node = Node(
                hostname=f"node_{i}",
                ip_address=f"192.168.1.{i+1}",
                operating_system="Linux" if i % 2 == 0 else "Windows",
                vulnerabilities=[],
                security_controls=["firewall"] if i % 3 == 0 else [],
            )
            nodes.append(node)
        
        from src.models.edge import Edge
        edges = []
        for i in range(23):
            edge = Edge(source=nodes[i].hostname, destination=nodes[i+1].hostname)
            edges.append(edge)
        
        return Network(nodes=nodes, edges=edges)
    
    def reset(
        self, 
        seed: Optional[int] = None, 
        options: Optional[Dict] = None
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Reset the environment to initial state."""
        super().reset(seed=seed)
        
        self.current_step = 0
        self.episode_reward = 0.0
        self.detection_history = np.zeros(5, dtype=np.float32)
        
        # Initialize attack state
        self.attack_state = AttackState(
            current_stage="RECONNAISSANCE",
            current_node=None,
            compromised_nodes=[],
            history=[],
            stage_entered_time={},
        )
        
        observation = self._get_observation()
        info = self._get_info()
        
        return observation, info
    
    def step(
        self,
        action
    ) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        """Execute one step in the environment.
        
        Args:
            action: Can be either:
                - Dict with keys: stage, technique, target, stealth
                - MultiDiscrete array: [stage, technique, target, stealth]
        """
        # Parse action - handle both Dict and MultiDiscrete formats
        if isinstance(action, dict):
            # Dict format
            stage_idx = action["stage"]
            technique_idx = action["technique"]
            target_idx = action["target"]
            stealth = action["stealth"]
        elif isinstance(action, np.ndarray):
            # MultiDiscrete format: [stage, technique, target, stealth]
            stage_idx = int(action[0])
            technique_idx = int(action[1])
            target_idx = int(action[2])
            stealth = int(action[3])
        else:
            # Assume it's a list or array-like
            stage_idx = int(action[0])
            technique_idx = int(action[1])
            target_idx = int(action[2])
            stealth = int(action[3])
        
        # Get stage enum
        stage = list(AttackStage)[stage_idx]
        
        # Get target node
        if target_idx < len(self.network.nodes):
            target_node = self.network.nodes[target_idx]
        else:
            target_node = self.network.nodes[0]
        
        # Create attack action
        attack_action = AttackAction(
            stage=stage.value,
            technique=f"T{technique_idx:04d}",
            source_node=self.attack_state.current_node or "attacker",
            target_node=target_node.hostname,
            expected_score=0.5,
        )
        
        # Execute attack attempt
        success_prob = self.exploitation_prob.calculate(
            cvss=0.5,
            exploit_availability=0.5,
            attacker_skill=0.5,
            patch_status=0.5,
            hardening=0.5,
        )
        
        detected_prob = self.detection_model.combine({
            "signature": 0.3,
            "behavioral": 0.3,
            "network": 0.3,
            "siem": 0.3,
            "human": 0.3,
        })
        
        success = self.np_random.random() < success_prob
        detected = self.np_random.random() < detected_prob
        
        # Create attack attempt
        attempt = AttackAttempt(
            action=attack_action,
            success=success,
            detected=detected,
            time_taken=1.0,
        )
        
        # Update state
        self.attack_state.history.append(attempt)
        
        if success:
            if target_node.hostname not in self.attack_state.compromised_nodes:
                self.attack_state.compromised_nodes.append(target_node.hostname)
            self.attack_state.current_node = target_node.hostname
            self.attack_state.current_stage = stage.value
        
        # Update detection history
        self.detection_history = np.roll(self.detection_history, -1)
        self.detection_history[-1] = float(detected)
        
        # Calculate reward
        reward = self._calculate_reward(success, detected, stealth)
        
        # Check termination
        terminated = stage == AttackStage.IMPACT or self.attack_state.current_stage == "IMPACT"
        truncated = self.current_step >= self.max_steps
        
        if terminated:
            reward += self.IMPACT_BONUS
        
        self.current_step += 1
        self.episode_reward += reward
        
        observation = self._get_observation()
        info = self._get_info()
        
        return observation, reward, terminated, truncated, info
    
    def _calculate_reward(
        self, 
        success: bool, 
        detected: bool, 
        stealth: int
    ) -> float:
        """Calculate multi-component reward."""
        # Stage progress reward
        current_stage_idx = list(AttackStage).index(
            AttackStage(self.attack_state.current_stage)
        ) if self.attack_state.current_stage else 0
        max_stage_idx = len(AttackStage) - 1
        stage_progress = current_stage_idx / max_stage_idx if max_stage_idx > 0 else 0
        
        # Success reward
        success_reward = 1.0 if success else 0.0
        
        # Stealth reward (higher stealth = lower detection)
        stealth_reward = 1.0 - (stealth * 0.5)  # 1.0 for stealth=0, 0.5 for stealth=1
        
        # Time penalty
        time_penalty = self.current_step / self.max_steps
        
        # Detection penalty
        detection_penalty = np.mean(self.detection_history)
        
        # Calculate weighted sum
        reward = (
            stage_progress * self.REWARD_STAGE_PROGRESS +
            success_reward * self.REWARD_SUCCESS +
            stealth_reward * self.REWARD_STEALTH -
            time_penalty * self.REWARD_TIME_PENALTY -
            detection_penalty * self.REWARD_DETECTION_PENALTY
        )
        
        # Clip reward
        reward = np.clip(reward, -self.REWARD_CLIP, self.REWARD_CLIP)
        
        return float(reward)
    
    def _get_observation(self) -> np.ndarray:
        """Get 72-dimensional observation vector."""
        obs = np.zeros(72, dtype=np.float32)
        
        # Current stage (one-hot, 14 dimensions)
        if self.attack_state and self.attack_state.current_stage:
            try:
                stage_idx = list(AttackStage).index(
                    AttackStage(self.attack_state.current_stage)
                )
                obs[stage_idx] = 1.0
            except ValueError:
                obs[0] = 1.0  # Default to RECONNAISSANCE
        else:
            obs[0] = 1.0  # Default to RECONNAISSANCE
        
        # Compromised nodes (24 binary)
        if self.attack_state and self.attack_state.compromised_nodes:
            for node_name in self.attack_state.compromised_nodes:
                # Extract node number from name
                if "_" in node_name:
                    try:
                        node_num = int(node_name.split("_")[1])
                        if node_num < 24:
                            obs[14 + node_num] = 1.0
                    except (ValueError, IndexError):
                        pass
        
        # Attacker position (one-hot, 24 dimensions)
        if self.attack_state and self.attack_state.current_node:
            if "_" in self.attack_state.current_node:
                try:
                    node_num = int(self.attack_state.current_node.split("_")[1])
                    if node_num < 24:
                        obs[38 + node_num] = 1.0
                except (ValueError, IndexError):
                    pass
        
        # Detection history (5 float)
        obs[62:67] = self.detection_history
        
        # Time elapsed (normalized)
        obs[67] = self.current_step / self.max_steps
        
        # Remaining budget (normalized)
        obs[68] = 1.0 - (self.current_step / self.max_steps)
        
        # Critical asset status (3 binary)
        # Check if critical nodes are compromised
        critical_indices = [5, 10, 15]  # Example critical nodes
        for i, idx in enumerate(critical_indices):
            if self.attack_state and idx < len(self.attack_state.compromised_nodes):
                obs[69 + i] = 1.0
        
        return obs
    
    def _get_info(self) -> Dict[str, Any]:
        """Get info dictionary."""
        return {
            "current_step": self.current_step,
            "current_stage": self.attack_state.current_stage if self.attack_state else "RECONNAISSANCE",
            "compromised_nodes": len(self.attack_state.compromised_nodes) if self.attack_state else 0,
            "episode_reward": self.episode_reward,
            "detection_rate": float(np.mean(self.detection_history)),
        }
    
    def get_action_mask(self) -> Dict[str, np.ndarray]:
        """
        Get action mask for valid action filtering.
        
        Returns:
            Dict with action masks for each action component
        """
        mask = {
            "stage": np.ones(14, dtype=np.int8),
            "technique": np.ones(90, dtype=np.int8),
            "target": np.ones(24, dtype=np.int8),
            "stealth": np.ones(2, dtype=np.int8),
        }
        
        # Mask invalid stage transitions
        if self.attack_state and self.attack_state.current_stage:
            try:
                current_stage = AttackStage(self.attack_state.current_stage)
                valid_transitions = self.stage_graph.get_valid_transitions(current_stage)
                
                for i, stage in enumerate(AttackStage):
                    if stage not in valid_transitions:
                        mask["stage"][i] = 0
            except ValueError:
                pass  # Keep all stages valid if current stage is invalid
        
        # Mask invalid target nodes
        if len(self.network.nodes) < 24:
            mask["target"][len(self.network.nodes):] = 0
        
        return mask
    
    def get_flat_action_mask(self) -> np.ndarray:
        """
        Get flat action mask for MultiDiscrete action space.
        
        Returns:
            Flat array of valid actions (for use with action masking)
        """
        mask = self.get_action_mask()
        # Return combined mask as flat array
        return np.concatenate([
            mask["stage"],
            mask["technique"],
            mask["target"],
            mask["stealth"],
        ])
    
    def get_valid_action_indices(self) -> np.ndarray:
        """
        Get valid action indices for the current state.
        
        Returns:
            Array of valid flat action indices
        """
        mask = self.get_action_mask()
        indices = []
        offset = 0
        
        # Stage: 0-13
        stage_indices = np.where(mask["stage"] == 1)[0]
        for s in stage_indices:
            for t in np.where(mask["technique"] == 1)[0]:
                for n in np.where(mask["target"] == 1)[0]:
                    for st in np.where(mask["stealth"] == 1)[0]:
                        idx = s * 90 * 24 * 2 + t * 24 * 2 + n * 2 + st
                        indices.append(idx)
        
        return np.array(indices, dtype=np.int64)

    def render(self):
        """Render the environment."""
        if self.render_mode == "ansi":
            return self._render_ansi()
        elif self.render_mode == "human":
            return self._render_human()
        return None
    
    def _render_ansi(self) -> str:
        """Render in ANSI mode."""
        lines = [
            f"Step: {self.current_step}/{self.max_steps}",
            f"Stage: {self.attack_state.current_stage if self.attack_state else 'N/A'}",
            f"Compromised: {len(self.attack_state.compromised_nodes) if self.attack_state else 0} nodes",
            f"Reward: {self.episode_reward:.2f}",
            f"Detection Rate: {np.mean(self.detection_history):.2f}",
        ]
        return "\n".join(lines)
    
    def _render_human(self):
        """Render in human mode."""
        print(self._render_ansi())
    
    def close(self):
        """Clean up resources."""
        pass


class CyberAttackEnvWithMask(CyberAttackEnv):
    """
    Extended environment with action masking support.
    
    This environment integrates with stable-baselines3's MaskablePPO
    for proper action masking during training.
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Override action space to include mask
        self.action_space = spaces.Dict({
            "stage": spaces.Discrete(14),
            "technique": spaces.Discrete(90),
            "target": spaces.Discrete(24),
            "stealth": spaces.Discrete(2),
        })
    
    def get_valid_action_indices(self) -> np.ndarray:
        """
        Get flattened valid action indices for MaskablePPO.
        
        Returns:
            Array of valid action indices
        """
        mask = self.get_action_mask()
        
        # Flatten mask for Dict action space
        valid_indices = []
        
        # Stage actions (0-13)
        for i in range(14):
            if mask["stage"][i]:
                valid_indices.append(i)
        
        # Technique actions (14-103)
        for i in range(90):
            if mask["technique"][i]:
                valid_indices.append(14 + i)
        
        # Target actions (104-127)
        for i in range(24):
            if mask["target"][i]:
                valid_indices.append(104 + i)
        
        # Stealth actions (128-129)
        for i in range(2):
            if mask["stealth"][i]:
                valid_indices.append(128 + i)
        
        return np.array(valid_indices, dtype=np.int32)
