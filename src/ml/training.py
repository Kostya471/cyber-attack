"""
TrainingPipeline - RL training orchestration for cyber attack simulation.

This module provides:
- Training with checkpointing every 100k steps
- TensorBoard logging
- Early stopping (no improvement for 100 episodes)
- Evaluation against baselines
"""

from __future__ import annotations

import os
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

from src.ml.attacker_agent import PPOAttackerAgent
from src.ml.environment import CyberAttackEnv


class TrainingCallback:
    """Custom callback for training progress tracking."""
    
    def __init__(
        self,
        checkpoint_freq: int = 100000,
        eval_freq: int = 10000,
        save_path: str = "models",
        verbose: int = 1,
    ):
        self.checkpoint_freq = checkpoint_freq
        self.eval_freq = eval_freq
        self.save_path = Path(save_path)
        self.verbose = verbose
        
        self.episode_count = 0
        self.step_count = 0
        self.best_reward = float('-inf')
        self.last_eval_step = 0
        self.last_checkpoint_step = 0
        
        # Create save directory
        self.save_path.mkdir(parents=True, exist_ok=True)
    
    def on_step(self, step: int, episode_reward: float) -> bool:
        """Called after each step."""
        self.step_count = step
        
        # Check for checkpoint
        if step - self.last_checkpoint_step >= self.checkpoint_freq:
            self.last_checkpoint_step = step
            return "checkpoint"
        
        # Check for evaluation
        if step - self.last_eval_step >= self.eval_freq:
            self.last_eval_step = step
            return "eval"
        
        return None
    
    def on_episode_end(
        self,
        episode: int,
        episode_reward: float,
        episode_length: int,
    ) -> bool:
        """Called at the end of each episode."""
        self.episode_count = episode
        
        # Track best reward
        if episode_reward > self.best_reward:
            self.best_reward = episode_reward
            return "new_best"
        
        return None


class TrainingPipeline:
    """
    Training pipeline for RL agent in cyber attack simulation.
    
    This class orchestrates the training process with:
    - Checkpointing every 100k steps
    - TensorBoard logging
    - Early stopping (no improvement for 100 episodes)
    - Evaluation against baselines
    """
    
    DEFAULT_CONFIG = {
        "total_timesteps": 1000000,
        "checkpoint_freq": 100000,
        "eval_freq": 10000,
        "early_stopping_patience": 100,
        "eval_episodes": 10,
        "save_path": "models",
        "tensorboard_log": "logs/tensorboard",
        "verbose": 1,
    }
    
    def __init__(
        self,
        env: Optional[CyberAttackEnv] = None,
        agent: Optional[PPOAttackerAgent] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize the training pipeline.
        
        Args:
            env: The Gymnasium environment
            agent: The PPO agent
            config: Training configuration
        """
        self.config = {**self.DEFAULT_CONFIG}
        if config:
            self.config.update(config)
        
        # Create environment if not provided
        self.env = env or CyberAttackEnv()
        
        # Create agent if not provided
        self.agent = agent or PPOAttackerAgent(
            env=self.env,
            tensorboard_log=self.config.get("tensorboard_log"),
            verbose=self.config.get("verbose", 1),
        )
        
        # Training state
        self.is_training = False
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        
        # Metrics tracking
        self.episode_rewards: List[float] = []
        self.episode_lengths: List[int] = []
        self.eval_results: List[Dict[str, float]] = []
        
        # Early stopping state
        self.best_eval_reward = float('-inf')
        self.episodes_without_improvement = 0
        self.early_stopped = False
    
    def train(
        self,
        total_timesteps: Optional[int] = None,
        callback: Optional[TrainingCallback] = None,
        progress_bar: bool = True,
    ) -> Dict[str, Any]:
        """
        Train the agent.
        
        Args:
            total_timesteps: Total number of training steps
            callback: Custom training callback
            progress_bar: Whether to show progress bar
            
        Returns:
            Training results dictionary
        """
        if total_timesteps is None:
            total_timesteps = self.config["total_timesteps"]
        
        self.is_training = True
        self.start_time = datetime.now()
        
        # Create default callback if not provided
        if callback is None:
            callback = TrainingCallback(
                checkpoint_freq=self.config["checkpoint_freq"],
                eval_freq=self.config["eval_freq"],
                save_path=self.config["save_path"],
                verbose=self.config.get("verbose", 1),
            )
        
        if self.config.get("verbose", 1) > 0:
            print(f"Starting training for {total_timesteps} timesteps...")
            print(f"Checkpoint every {self.config['checkpoint_freq']} steps")
            print(f"Early stopping patience: {self.config['early_stopping_patience']} episodes")
        
        # Train the agent
        try:
            self.agent.train(
                total_timesteps=total_timesteps,
                log_interval=100,
                progress_bar=False,  # Disable progress bar to avoid tqdm/rich dependency
            )
        except KeyboardInterrupt:
            if self.config.get("verbose", 1) > 0:
                print("Training interrupted by user")
        finally:
            self.is_training = False
            self.end_time = datetime.now()
        
        # Return training results
        return self.get_training_results()
    
    def train_with_evaluation(
        self,
        total_timesteps: int,
        eval_env: Optional[CyberAttackEnv] = None,
    ) -> Dict[str, Any]:
        """
        Train with periodic evaluation and early stopping.
        
        Args:
            total_timesteps: Total training steps
            eval_env: Environment for evaluation
            
        Returns:
            Training results
        """
        if eval_env is None:
            eval_env = self.env
        
        self.is_training = True
        self.start_time = datetime.now()
        
        episodes_since_last_eval = 0
        checkpoint_steps = 0
        
        # Training loop with manual evaluation
        eval_freq = self.config["eval_freq"]
        checkpoint_freq = self.config["checkpoint_freq"]
        patience = self.config["early_stopping_patience"]
        
        if self.config.get("verbose", 1) > 0:
            print(f"Training with evaluation every {eval_freq} steps")
        
        # Run training in chunks for evaluation
        chunk_size = min(eval_freq, total_timesteps)
        remaining_steps = total_timesteps
        
        while remaining_steps > 0:
            steps_to_train = min(chunk_size, remaining_steps)
            
            # Train for chunk
            self.agent.train(
                total_timesteps=steps_to_train,
                progress_bar=False,
                log_interval=None,
            )
            
            remaining_steps -= steps_to_train
            checkpoint_steps += steps_to_train
            
            # Evaluate
            eval_result = self.agent.evaluate(
                env=eval_env,
                n_episodes=self.config["eval_episodes"],
            )
            self.eval_results.append(eval_result)
            
            # Check for improvement
            if eval_result["mean_reward"] > self.best_eval_reward:
                self.best_eval_reward = eval_result["mean_reward"]
                self.episodes_without_improvement = 0
                
                # Save best model
                best_path = os.path.join(
                    self.config["save_path"],
                    "rl_attacker_best"
                )
                self.agent.save(best_path)
                
                if self.config.get("verbose", 1) > 0:
                    print(f"New best! Mean reward: {eval_result['mean_reward']:.2f}")
            else:
                self.episodes_without_improvement += 1
            
            # Checkpoint
            if checkpoint_steps >= checkpoint_freq:
                checkpoint_path = os.path.join(
                    self.config["save_path"],
                    f"rl_attacker_{checkpoint_steps}_steps"
                )
                self.agent.save(checkpoint_path)
                checkpoint_steps = 0
                
                if self.config.get("verbose", 1) > 0:
                    print(f"Checkpoint saved at {total_timesteps - remaining_steps} steps")
            
            # Early stopping check
            if self.episodes_without_improvement >= patience:
                self.early_stopped = True
                if self.config.get("verbose", 1) > 0:
                    print(f"Early stopping triggered after {patience} episodes without improvement")
                break
        
        self.is_training = False
        self.end_time = datetime.now()
        
        return self.get_training_results()
    
    def evaluate(
        self,
        env: Optional[CyberAttackEnv] = None,
        n_episodes: Optional[int] = None,
    ) -> Dict[str, float]:
        """
        Evaluate the agent against baselines.
        
        Args:
            env: Environment for evaluation
            n_episodes: Number of evaluation episodes
            
        Returns:
            Evaluation metrics
        """
        if n_episodes is None:
            n_episodes = self.config.get("eval_episodes", 10)
        
        return self.agent.evaluate(env=env, n_episodes=n_episodes)
    
    def compare_with_baselines(
        self,
        env: Optional[CyberAttackEnv] = None,
        n_episodes: int = 100,
    ) -> Dict[str, Dict[str, float]]:
        """
        Compare RL agent with baseline strategies.
        
        Args:
            env: Environment for comparison
            n_episodes: Number of episodes per agent
            
        Returns:
            Comparison results
        """
        if env is None:
            env = self.env
        
        results = {}
        
        # Evaluate RL agent
        if self.config.get("verbose", 1) > 0:
            print("Evaluating RL agent...")
        results["rl"] = self.agent.evaluate(env=env, n_episodes=n_episodes)
        
        # Evaluate random agent
        if self.config.get("verbose", 1) > 0:
            print("Evaluating Random agent...")
        results["random"] = self._evaluate_random(env, n_episodes)
        
        # Evaluate adaptive agent (simple rule-based)
        if self.config.get("verbose", 1) > 0:
            print("Evaluating Adaptive agent...")
        results["adaptive"] = self._evaluate_adaptive(env, n_episodes)
        
        return results
    
    def _evaluate_random(
        self,
        env: CyberAttackEnv,
        n_episodes: int,
    ) -> Dict[str, float]:
        """Evaluate random baseline agent."""
        episode_rewards = []
        episode_lengths = []
        
        for _ in range(n_episodes):
            obs, info = env.reset()
            done = False
            episode_reward = 0
            episode_length = 0
            
            while not done:
                # Random action - MultiDiscrete format [stage, technique, target, stealth]
                action = env.action_space.sample()
                
                obs, reward, terminated, truncated, info = env.step(action)
                done = terminated or truncated
                
                episode_reward += reward
                episode_length += 1
            
            episode_rewards.append(episode_reward)
            episode_lengths.append(episode_length)
        
        return {
            "mean_reward": np.mean(episode_rewards),
            "std_reward": np.std(episode_rewards),
            "mean_length": np.mean(episode_lengths),
        }
    
    def _evaluate_adaptive(
        self,
        env: CyberAttackEnv,
        n_episodes: int,
    ) -> Dict[str, float]:
        """Evaluate adaptive (rule-based) baseline agent."""
        episode_rewards = []
        episode_lengths = []
        
        for _ in range(n_episodes):
            obs, info = env.reset()
            done = False
            episode_reward = 0
            episode_length = 0
            
            while not done:
                # Simple adaptive action: prefer next stage
                mask = env.get_action_mask()
                
                # Find valid stage
                valid_stages = np.where(mask["stage"] == 1)[0]
                if len(valid_stages) > 0:
                    stage = int(valid_stages[0])
                else:
                    stage = 0
                
                # MultiDiscrete action format [stage, technique, target, stealth]
                action = np.array([stage, 0, 0, 0], dtype=np.int64)
                
                obs, reward, terminated, truncated, info = env.step(action)
                done = terminated or truncated
                
                episode_reward += reward
                episode_length += 1
            
            episode_rewards.append(episode_reward)
            episode_lengths.append(episode_length)
        
        return {
            "mean_reward": np.mean(episode_rewards),
            "std_reward": np.std(episode_rewards),
            "mean_length": np.mean(episode_lengths),
        }
    
    def get_training_results(self) -> Dict[str, Any]:
        """Get training results summary."""
        duration = None
        if self.start_time and self.end_time:
            duration = (self.end_time - self.start_time).total_seconds()
        
        # Get episode count from the training stats
        episodes = self.episode_count if hasattr(self, 'episode_count') else 0
        
        return {
            "total_episodes": episodes,
            "total_timesteps": self.agent.model.num_timesteps,
            "best_eval_reward": self.best_eval_reward,
            "eval_results": self.eval_results,
            "early_stopped": self.early_stopped,
            "duration_seconds": duration,
            "training_start": self.start_time.isoformat() if self.start_time else None,
            "training_end": self.end_time.isoformat() if self.end_time else None,
        }
    
    def save(self, path: str) -> None:
        """Save the trained agent."""
        self.agent.save(path)
    
    def load(self, path: str) -> None:
        """Load a trained agent."""
        self.agent.load(path)
    
    def close(self) -> None:
        """Clean up resources."""
        self.agent.close()
        if self.env is not None:
            self.env.close()
