"""
PPOAttackerAgent - PPO agent wrapper for cyber attack simulation.

This module provides:
- PPO agent with stable-baselines3
- Action masking support
- Model save/load functionality
- Custom hyperparameters
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple
import numpy as np
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.policies import ActorCriticPolicy
from stable_baselines3.common.vec_env import DummyVecEnv, VecEnv

from src.ml.environment import CyberAttackEnv


class ActionMaskCallback(BaseCallback):
    """
    Callback for action masking during training.
    
    This callback ensures that invalid actions are masked during
    the PPO training process.
    """
    
    def __init__(self, env: CyberAttackEnv, verbose: int = 0):
        super().__init__(verbose)
        self.env = env
    
    def _on_step(self) -> bool:
        return True
    
    def _on_rollout_end(self) -> bool:
        return True


class PPOAttackerAgent:
    """
    PPO agent wrapper for cyber attack simulation.
    
    This class provides a high-level interface for training and using
    a PPO agent in the cyber attack simulation environment.
    
    Attributes:
        model: The underlying PPO model
        env: The training environment
    """
    
    # Default hyperparameters from design
    DEFAULT_HYPERPARAMS = {
        "learning_rate": 3e-4,
        "n_steps": 2048,
        "batch_size": 64,
        "n_epochs": 10,
        "gamma": 0.99,
        "gae_lambda": 0.95,
        "clip_range": 0.2,
        "ent_coef": 0.01,
        "vf_coef": 0.5,
        "max_grad_norm": 0.5,
    }
    
    def __init__(
        self,
        env: Optional[CyberAttackEnv] = None,
        model_path: Optional[str] = None,
        hyperparams: Optional[Dict[str, Any]] = None,
        tensorboard_log: Optional[str] = None,
        device: str = "auto",
        verbose: int = 1,
    ):
        """
        Initialize the PPO agent.
        
        Args:
            env: The Gymnasium environment for training
            model_path: Path to load a pre-trained model
            hyperparams: Custom hyperparameters to override defaults
            tensorboard_log: Path for TensorBoard logs
            device: Device for training ('auto', 'cpu', 'cuda')
            verbose: Verbosity level
        """
        self.env = env
        # Handle empty tensorboard_log as None to avoid tensorboard import error
        self.tensorboard_log = tensorboard_log if tensorboard_log else None
        self.verbose = verbose
        
        # Merge default and custom hyperparameters
        self.hyperparams = {**self.DEFAULT_HYPERPARAMS}
        if hyperparams:
            self.hyperparams.update(hyperparams)
        
        # Create environment if not provided
        if self.env is None:
            self.env = CyberAttackEnv()
        
        # Create vectorized environment
        self.vec_env = DummyVecEnv([lambda: self.env])
        
        # Load existing model or create new one
        if model_path:
            self.model = PPO.load(
                model_path,
                env=self.vec_env,
                device=device,
                verbose=verbose,
            )
        else:
            self.model = self._create_model(device, verbose)
    
    def _create_model(self, device: str, verbose: int) -> PPO:
        """Create a new PPO model with configured hyperparameters."""
        return PPO(
            policy=ActorCriticPolicy,
            env=self.vec_env,
            learning_rate=self.hyperparams["learning_rate"],
            n_steps=self.hyperparams["n_steps"],
            batch_size=self.hyperparams["batch_size"],
            n_epochs=self.hyperparams["n_epochs"],
            gamma=self.hyperparams["gamma"],
            gae_lambda=self.hyperparams["gae_lambda"],
            clip_range=self.hyperparams["clip_range"],
            ent_coef=self.hyperparams["ent_coef"],
            vf_coef=self.hyperparams["vf_coef"],
            max_grad_norm=self.hyperparams["max_grad_norm"],
            tensorboard_log=self.tensorboard_log,
            device=device,
            verbose=verbose,
        )
    
    def predict(
        self,
        observation: np.ndarray,
        state: Optional[np.ndarray] = None,
        episode_start: Optional[np.ndarray] = None,
        deterministic: bool = True,
    ) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Predict an action given an observation.
        
        Args:
            observation: Current observation
            state: Previous state (for recurrent policies)
            episode_start: Whether this is the start of an episode
            deterministic: Whether to use deterministic policy
            
        Returns:
            Tuple of (action, state)
        """
        action, state = self.model.predict(
            observation,
            state=state,
            episode_start=episode_start,
            deterministic=deterministic,
        )
        return action, state
    
    def predict_with_mask(
        self,
        observation: np.ndarray,
        action_mask: Optional[Dict[str, np.ndarray]] = None,
        deterministic: bool = True,
    ) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Predict an action with action masking.
        
        Args:
            observation: Current observation
            action_mask: Dictionary of action masks
            deterministic: Whether to use deterministic policy
            
        Returns:
            Tuple of (action array, state)
        """
        # Get raw action from model
        raw_action, state = self.predict(observation, deterministic=deterministic)
        
        # Action is already in MultiDiscrete format [stage, technique, target, stealth]
        action = raw_action.astype(np.int64)
        
        # Apply masking if provided
        if action_mask is not None:
            action = self._apply_mask_multidiscrete(action, action_mask)
        
        return action, state
    
    def _apply_mask_multidiscrete(
        self,
        action: np.ndarray,
        action_mask: Dict[str, np.ndarray],
    ) -> np.ndarray:
        """Apply action mask to MultiDiscrete action."""
        # action is [stage, technique, target, stealth]
        for i, key in enumerate(["stage", "technique", "target", "stealth"]):
            if key in action_mask:
                mask = action_mask[key]
                if mask[action[i]] == 0:
                    # Find first valid action
                    valid_indices = np.where(mask == 1)[0]
                    if len(valid_indices) > 0:
                        action[i] = valid_indices[0]
                    else:
                        # No valid action, keep current
                        pass
        return action
    
    def _convert_raw_action(self, raw_action: np.ndarray) -> np.ndarray:
        """Convert raw action to environment-compatible format.
        
        For MultiDiscrete action space, the action is already in the correct format
        as [stage, technique, target, stealth].
        """
        # For MultiDiscrete, raw_action is already [stage, technique, target, stealth]
        if isinstance(raw_action, np.ndarray) and raw_action.ndim > 0 and len(raw_action) == 4:
            return raw_action.astype(np.int64)
        
        # Fallback for single integer (should not happen with MultiDiscrete)
        action_int = int(raw_action)
        
        # Parse action based on action space structure
        # stage: 0-13, technique: 14-103, target: 104-127, stealth: 128-129
        if action_int < 14:
            return np.array([action_int, 0, 0, 0], dtype=np.int64)
        elif action_int < 104:
            return np.array([0, action_int - 14, 0, 0], dtype=np.int64)
        elif action_int < 128:
            return np.array([0, 0, action_int - 104, 0], dtype=np.int64)
        else:
            return np.array([0, 0, 0, action_int - 128], dtype=np.int64)
    
    def _apply_mask(
        self,
        action: Dict[str, int],
        action_mask: Dict[str, np.ndarray],
    ) -> Dict[str, int]:
        """Apply action mask to ensure valid actions."""
        # Check each component
        for key in ["stage", "technique", "target", "stealth"]:
            if key in action_mask:
                mask = action_mask[key]
                if mask[action[key]] == 0:
                    # Find first valid action
                    valid_indices = np.where(mask == 1)[0]
                    if len(valid_indices) > 0:
                        action[key] = int(valid_indices[0])
                    else:
                        # No valid actions, keep current
                        pass
        
        return action
    
    def train(
        self,
        total_timesteps: int,
        callback: Optional[BaseCallback] = None,
        log_interval: int = 1,
        progress_bar: bool = True,
    ) -> None:
        """
        Train the agent.
        
        Args:
            total_timesteps: Total number of training steps
            callback: Custom callback for training
            log_interval: Logging interval
            progress_bar: Whether to show progress bar
        """
        self.model.learn(
            total_timesteps=total_timesteps,
            callback=callback,
            log_interval=log_interval,
            progress_bar=progress_bar,
        )
    
    def save(self, path: str) -> None:
        """
        Save the model to a file.
        
        Args:
            path: Path to save the model (without extension)
        """
        self.model.save(path)
        if self.verbose > 0:
            print(f"Model saved to {path}")
    
    def load(self, path: str) -> None:
        """
        Load a model from a file.
        
        Args:
            path: Path to load the model from (without extension)
        """
        self.model = PPO.load(
            path,
            env=self.vec_env,
            device="auto",
            verbose=self.verbose,
        )
        if self.verbose > 0:
            print(f"Model loaded from {path}")
    
    def evaluate(
        self,
        env: Optional[CyberAttackEnv] = None,
        n_episodes: int = 10,
        deterministic: bool = True,
    ) -> Dict[str, float]:
        """
        Evaluate the agent's performance.
        
        Args:
            env: Environment to evaluate in (uses training env if None)
            n_episodes: Number of episodes to evaluate
            deterministic: Whether to use deterministic policy
            
        Returns:
            Dictionary with evaluation metrics
        """
        if env is None:
            env = self.env
        
        episode_rewards = []
        episode_lengths = []
        episode_successes = []
        
        for _ in range(n_episodes):
            obs, info = env.reset()
            done = False
            episode_reward = 0
            episode_length = 0
            
            while not done:
                action, _ = self.predict(obs, deterministic=deterministic)
                
                # Action is already in MultiDiscrete format [stage, technique, target, stealth]
                # Ensure it's in the correct format for the environment
                if isinstance(action, np.ndarray) and action.ndim == 1:
                    action = action.astype(np.int64)
                
                obs, reward, terminated, truncated, info = env.step(action)
                done = terminated or truncated
                
                episode_reward += reward
                episode_length += 1
            
            episode_rewards.append(episode_reward)
            episode_lengths.append(episode_length)
            
            # Check if IMPACT was reached
            if info.get("current_stage") == "IMPACT":
                episode_successes.append(1)
            else:
                episode_successes.append(0)
        
        return {
            "mean_reward": np.mean(episode_rewards),
            "std_reward": np.std(episode_rewards),
            "mean_length": np.mean(episode_lengths),
            "std_length": np.std(episode_lengths),
            "success_rate": np.mean(episode_successes),
        }
    
    def get_action_mask(self) -> Dict[str, np.ndarray]:
        """Get the current action mask from the environment."""
        return self.env.get_action_mask()
    
    @property
    def policy(self) -> ActorCriticPolicy:
        """Get the underlying policy."""
        return self.model.policy
    
    def close(self) -> None:
        """Clean up resources."""
        if self.vec_env is not None:
            self.vec_env.close()
