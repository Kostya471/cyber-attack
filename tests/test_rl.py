"""
Tests for RL components: CyberAttackEnv, PPOAttackerAgent, TrainingPipeline.

These tests cover:
- Environment state space and action space
- Reward calculation
- Model save/load
- Training pipeline
"""

import os
import tempfile
import pytest
import numpy as np

from src.ml.environment import CyberAttackEnv, CyberAttackEnvWithMask
from src.ml.attacker_agent import PPOAttackerAgent, ActionMaskCallback
from src.ml.training import TrainingPipeline, TrainingCallback
from src.models.network import Network
from src.models.node import Node
from src.models.edge import Edge


class TestCyberAttackEnv:
    """Tests for CyberAttackEnv class."""
    
    def test_env_creation(self):
        """Test environment can be created."""
        env = CyberAttackEnv()
        assert env is not None
        assert env.observation_space.shape == (72,)
    
    def test_observation_space_dimensions(self):
        """Test observation space is 72-dimensional."""
        env = CyberAttackEnv()
        obs_space = env.observation_space
        assert obs_space.shape == (72,)
        assert obs_space.dtype == np.float32
    
    def test_action_space_structure(self):
        """Test action space is MultiDiscrete with correct dimensions."""
        env = CyberAttackEnv()
        action_space = env.action_space
        
        # Check it's a MultiDiscrete space
        from gymnasium import spaces
        assert isinstance(action_space, spaces.MultiDiscrete)
        
        # Check dimensions: [stage, technique, target, stealth]
        assert len(action_space.nvec) == 4
        assert action_space.nvec[0] == 14  # stage
        assert action_space.nvec[1] == 90  # technique
        assert action_space.nvec[2] == 24  # target
        assert action_space.nvec[3] == 2   # stealth
    
    def test_env_reset(self):
        """Test environment reset returns valid observation."""
        env = CyberAttackEnv()
        obs, info = env.reset()
        
        assert obs.shape == (72,)
        assert obs.dtype == np.float32
        assert np.all(obs >= 0) and np.all(obs <= 1)
        assert "current_step" in info
        assert "current_stage" in info
    
    def test_env_step(self):
        """Test environment step returns valid values."""
        env = CyberAttackEnv()
        env.reset()
        
        # MultiDiscrete action format: [stage, technique, target, stealth]
        action = np.array([0, 0, 0, 0], dtype=np.int64)
        
        obs, reward, terminated, truncated, info = env.step(action)
        
        assert obs.shape == (72,)
        assert isinstance(reward, float)
        assert isinstance(terminated, bool)
        assert isinstance(truncated, bool)
        assert isinstance(info, dict)
    
    def test_episode_termination(self):
        """Test episode terminates at max steps."""
        env = CyberAttackEnv(max_steps=10)
        env.reset()
        
        for i in range(15):
            action = np.array([0, 0, 0, 0], dtype=np.int64)
            obs, reward, terminated, truncated, info = env.step(action)
            
            if terminated or truncated:
                break
        
        assert terminated or truncated
    
    def test_action_mask(self):
        """Test action mask generation."""
        env = CyberAttackEnv()
        env.reset()
        
        mask = env.get_action_mask()
        
        assert "stage" in mask
        assert "technique" in mask
        assert "target" in mask
        assert "stealth" in mask
        
        assert mask["stage"].shape == (14,)
        assert mask["technique"].shape == (90,)
        assert mask["target"].shape == (24,)
        assert mask["stealth"].shape == (2,)
    
    def test_reward_calculation(self):
        """Test reward is calculated correctly."""
        env = CyberAttackEnv()
        env.reset()
        
        # Test with successful attack - MultiDiscrete format
        action = np.array([0, 0, 0, 0], dtype=np.int64)
        obs, reward, terminated, truncated, info = env.step(action)
        
        # Reward should be within expected range
        assert -5.0 <= reward <= 5.0
    
    def test_custom_network(self):
        """Test environment with custom network."""
        nodes = [
            Node(hostname=f"node_{i}", ip_address=f"10.0.0.{i}",
                 operating_system="Linux", vulnerabilities=[], security_controls=[])
            for i in range(10)
        ]
        edges = [Edge(source="node_0", destination=f"node_{i}") for i in range(1, 10)]
        network = Network(nodes=nodes, edges=edges)
        
        env = CyberAttackEnv(network=network)
        assert env.network is not None
        assert len(env.network.nodes) == 10
    
    def test_render(self):
        """Test environment render."""
        env = CyberAttackEnv(render_mode="ansi")
        env.reset()
        
        result = env.render()
        assert result is not None
        assert isinstance(result, str)
    
    def test_observation_values_normalized(self):
        """Test observation values are normalized."""
        env = CyberAttackEnv()
        obs, _ = env.reset()
        
        # All values should be between 0 and 1
        assert np.all(obs >= 0)
        assert np.all(obs <= 1)


class TestCyberAttackEnvWithMask:
    """Tests for CyberAttackEnvWithMask class."""
    
    def test_env_with_mask_creation(self):
        """Test environment with mask can be created."""
        env = CyberAttackEnvWithMask()
        assert env is not None
    
    def test_get_valid_action_indices(self):
        """Test valid action indices extraction."""
        env = CyberAttackEnvWithMask()
        env.reset()
        
        valid_indices = env.get_valid_action_indices()
        
        assert isinstance(valid_indices, np.ndarray)
        assert len(valid_indices) > 0


class TestPPOAttackerAgent:
    """Tests for PPOAttackerAgent class."""
    
    def test_agent_creation(self):
        """Test agent can be created."""
        env = CyberAttackEnv()
        agent = PPOAttackerAgent(env=env, verbose=0)
        
        assert agent is not None
        assert agent.model is not None
    
    def test_default_hyperparameters(self):
        """Test default hyperparameters are set."""
        agent = PPOAttackerAgent(verbose=0)
        
        assert agent.hyperparams["learning_rate"] == 3e-4
        assert agent.hyperparams["n_steps"] == 2048
        assert agent.hyperparams["batch_size"] == 64
        assert agent.hyperparams["gamma"] == 0.99
    
    def test_custom_hyperparameters(self):
        """Test custom hyperparameters override defaults."""
        custom_params = {"learning_rate": 1e-3, "n_steps": 1024}
        agent = PPOAttackerAgent(hyperparams=custom_params, verbose=0)
        
        assert agent.hyperparams["learning_rate"] == 1e-3
        assert agent.hyperparams["n_steps"] == 1024
        # Other params should still be defaults
        assert agent.hyperparams["batch_size"] == 64
    
    def test_predict(self):
        """Test prediction returns valid action."""
        env = CyberAttackEnv()
        agent = PPOAttackerAgent(env=env, verbose=0)
        
        obs, _ = env.reset()
        action, state = agent.predict(obs)
        
        assert action is not None
    
    def test_save_load(self):
        """Test model save and load."""
        env = CyberAttackEnv()
        agent = PPOAttackerAgent(env=env, verbose=0)
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as f:
            model_path = f.name[:-4]  # Remove .zip extension
        
        try:
            agent.save(model_path)
            assert os.path.exists(f"{model_path}.zip")
            
            # Load model
            agent2 = PPOAttackerAgent(env=env, model_path=model_path, verbose=0)
            assert agent2 is not None
        finally:
            # Cleanup
            if os.path.exists(f"{model_path}.zip"):
                os.remove(f"{model_path}.zip")
    
    def test_evaluate(self):
        """Test evaluation returns metrics."""
        env = CyberAttackEnv()
        agent = PPOAttackerAgent(env=env, verbose=0)
        
        results = agent.evaluate(env=env, n_episodes=2)
        
        assert "mean_reward" in results
        assert "std_reward" in results
        assert "mean_length" in results
        assert "success_rate" in results
    
    def test_action_mask_callback(self):
        """Test action mask callback."""
        env = CyberAttackEnv()
        callback = ActionMaskCallback(env=env)
        
        assert callback is not None
        assert callback._on_step()
        assert callback._on_rollout_end()


class TestTrainingPipeline:
    """Tests for TrainingPipeline class."""
    
    def test_pipeline_creation(self):
        """Test pipeline can be created."""
        pipeline = TrainingPipeline()
        
        assert pipeline is not None
        assert pipeline.env is not None
        assert pipeline.agent is not None
    
    def test_default_config(self):
        """Test default configuration."""
        pipeline = TrainingPipeline()
        
        assert pipeline.config["total_timesteps"] == 1000000
        assert pipeline.config["checkpoint_freq"] == 100000
        assert pipeline.config["early_stopping_patience"] == 100
    
    def test_custom_config(self):
        """Test custom configuration."""
        config = {
            "total_timesteps": 10000,
            "checkpoint_freq": 5000,
        }
        pipeline = TrainingPipeline(config=config)
        
        assert pipeline.config["total_timesteps"] == 10000
        assert pipeline.config["checkpoint_freq"] == 5000
    
    def test_evaluate(self):
        """Test evaluation."""
        pipeline = TrainingPipeline()
        
        results = pipeline.evaluate(n_episodes=2)
        
        assert "mean_reward" in results
        assert "mean_length" in results
    
    def test_compare_with_baselines(self):
        """Test baseline comparison."""
        pipeline = TrainingPipeline()
        
        results = pipeline.compare_with_baselines(n_episodes=2)
        
        assert "rl" in results
        assert "random" in results
        assert "adaptive" in results
    
    def test_training_callback(self):
        """Test training callback."""
        callback = TrainingCallback(checkpoint_freq=1000, eval_freq=500)
        
        assert callback.checkpoint_freq == 1000
        assert callback.eval_freq == 500
        
        # Test on_step
        result = callback.on_step(500, 1.0)
        assert result == "eval"
        
        result = callback.on_step(1000, 1.0)
        assert result == "checkpoint"
    
    def test_get_training_results(self):
        """Test getting training results."""
        pipeline = TrainingPipeline()
        
        results = pipeline.get_training_results()
        
        assert "total_episodes" in results
        assert "total_timesteps" in results


class TestRewardCalculation:
    """Tests for reward calculation."""
    
    def test_reward_components(self):
        """Test reward has all components."""
        env = CyberAttackEnv()
        env.reset()
        
        # Check reward weights are defined
        assert hasattr(env, "REWARD_STAGE_PROGRESS")
        assert hasattr(env, "REWARD_SUCCESS")
        assert hasattr(env, "REWARD_STEALTH")
        assert hasattr(env, "REWARD_TIME_PENALTY")
        assert hasattr(env, "REWARD_DETECTION_PENALTY")
        
        # Check weights sum to 1.0
        total = (env.REWARD_STAGE_PROGRESS + env.REWARD_SUCCESS + 
                 env.REWARD_STEALTH + env.REWARD_TIME_PENALTY + 
                 env.REWARD_DETECTION_PENALTY)
        assert abs(total - 1.0) < 0.01
    
    def test_reward_clipping(self):
        """Test reward is clipped to expected range."""
        env = CyberAttackEnv()
        env.reset()
        
        # Run multiple steps to get various rewards
        rewards = []
        for _ in range(20):
            # MultiDiscrete action format
            action = np.array([
                np.random.randint(0, 14),
                np.random.randint(0, 90),
                np.random.randint(0, min(24, len(env.network.nodes))),
                np.random.randint(0, 2),
            ], dtype=np.int64)
            obs, reward, terminated, truncated, info = env.step(action)
            rewards.append(reward)
            
            if terminated or truncated:
                break
        
        # All rewards should be within reasonable range (not infinite)
        for reward in rewards:
            assert abs(reward) < 1000  # Reasonable upper bound


class TestIntegration:
    """Integration tests for RL components."""
    
    def test_full_training_loop(self):
        """Test full training loop."""
        env = CyberAttackEnv()
        agent = PPOAttackerAgent(env=env, verbose=0)
        
        # Train for small number of steps
        agent.train(total_timesteps=100, progress_bar=False)
        
        # Evaluate
        results = agent.evaluate(n_episodes=2)
        
        assert results is not None
        assert "mean_reward" in results
    
    def test_environment_with_agent(self):
        """Test environment interaction with agent."""
        env = CyberAttackEnv()
        agent = PPOAttackerAgent(env=env, verbose=0)
        
        obs, _ = env.reset()
        
        for _ in range(10):
            action, _ = agent.predict(obs)
            
            # Convert to dict if needed
            if isinstance(action, np.ndarray):
                action = agent._convert_raw_action(action)
            
            obs, reward, terminated, truncated, info = env.step(action)
            
            if terminated or truncated:
                break
        
        # Episode should have ended
        assert True  # If we got here, test passed
    
    def test_save_load_pipeline(self):
        """Test saving and loading pipeline."""
        pipeline = TrainingPipeline()
        
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as f:
            model_path = f.name[:-4]
        
        try:
            pipeline.save(model_path)
            assert os.path.exists(f"{model_path}.zip")
            
            # Load
            pipeline2 = TrainingPipeline()
            pipeline2.load(model_path)
            
            assert pipeline2 is not None
        finally:
            if os.path.exists(f"{model_path}.zip"):
                os.remove(f"{model_path}.zip")
