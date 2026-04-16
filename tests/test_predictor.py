"""
Tests for RiskPredictor - Random Forest based risk prediction.

These tests cover:
- Feature extraction
- Model training
- Prediction with confidence intervals
- Model save/load
"""

import os
import tempfile
import pytest
import numpy as np

from src.ml.predictor import RiskPredictor, generate_synthetic_training_data


class TestRiskPredictor:
    """Tests for RiskPredictor class."""
    
    def test_predictor_creation(self):
        """Test predictor can be created."""
        predictor = RiskPredictor()
        
        assert predictor is not None
        assert predictor.n_estimators == 100
        assert predictor.max_depth == 10
    
    def test_custom_parameters(self):
        """Test custom parameters."""
        predictor = RiskPredictor(n_estimators=50, max_depth=5, random_state=123)
        
        assert predictor.n_estimators == 50
        assert predictor.max_depth == 5
        assert predictor.random_state == 123
    
    def test_feature_dimension(self):
        """Test feature dimension is 46."""
        predictor = RiskPredictor()
        
        assert predictor.FEATURE_DIM == 46
        assert predictor.NETWORK_FEATURES == 24
        assert predictor.ATTACKER_FEATURES == 10
        assert predictor.HISTORICAL_FEATURES == 8
        assert predictor.HUMAN_FACTOR_FEATURES == 4
    
    def test_extract_features(self):
        """Test feature extraction."""
        predictor = RiskPredictor()
        
        network_config = {
            "nodes": [
                {"hostname": "node_0", "compromised": True},
                {"hostname": "node_1", "compromised": False},
            ]
        }
        attacker_profile = {
            "skill_level": 0.8,
            "resources": 0.6,
            "persistence": 0.7,
        }
        
        features = predictor.extract_features(network_config, attacker_profile)
        
        assert features.shape == (46,)
        assert features.dtype == np.float32
    
    def test_extract_features_defaults(self):
        """Test feature extraction with defaults."""
        predictor = RiskPredictor()
        
        features = predictor.extract_features({}, {})
        
        assert features.shape == (46,)
        # Default values should be 0.5
        assert np.all(features >= 0)
        assert np.all(features <= 1)
    
    def test_extract_features_with_historical(self):
        """Test feature extraction with historical metrics."""
        predictor = RiskPredictor()
        
        network_config = {"nodes": []}
        attacker_profile = {}
        historical_metrics = {
            "avg_steps_to_impact": 30,
            "success_rate": 0.7,
            "detection_rate": 0.3,
        }
        
        features = predictor.extract_features(
            network_config, attacker_profile, historical_metrics
        )
        
        assert features.shape == (46,)
    
    def test_extract_features_with_human_factor(self):
        """Test feature extraction with human factor scores."""
        predictor = RiskPredictor()
        
        network_config = {"nodes": []}
        attacker_profile = {}
        human_factor_scores = {
            "phishing_susceptibility": 0.4,
            "security_awareness": 0.8,
        }
        
        features = predictor.extract_features(
            network_config, attacker_profile, None, human_factor_scores
        )
        
        assert features.shape == (46,)
    
    def test_train(self):
        """Test model training."""
        predictor = RiskPredictor(n_estimators=10)
        
        # Generate synthetic data
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        
        results = predictor.train(X, y_compromised, y_time, verbose=0)
        
        assert predictor.is_trained
        assert "classifier_accuracy" in results
        assert "regressor_r2" in results
    
    def test_train_from_simulation_data(self):
        """Test training from simulation data."""
        predictor = RiskPredictor(n_estimators=10)
        
        simulation_data = generate_synthetic_training_data(n_samples=50)
        
        results = predictor.train_from_simulation_data(simulation_data, verbose=0)
        
        assert predictor.is_trained
        assert "classifier_accuracy" in results
    
    def test_predict_compromised(self):
        """Test compromise prediction."""
        predictor = RiskPredictor(n_estimators=10)
        
        # Train first
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        predictor.train(X, y_compromised, y_time, verbose=0)
        
        # Predict
        features = np.random.rand(46).astype(np.float32)
        result = predictor.predict_compromised(features)
        
        assert "prediction" in result
        assert "probability" in result
        assert result["prediction"] in [0, 1]
        assert 0 <= result["probability"] <= 1
    
    def test_predict_compromised_with_confidence(self):
        """Test compromise prediction with confidence interval."""
        predictor = RiskPredictor(n_estimators=10)
        
        # Train
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        predictor.train(X, y_compromised, y_time, verbose=0)
        
        # Predict with confidence
        features = np.random.rand(46).astype(np.float32)
        result = predictor.predict_compromised(features, return_confidence=True)
        
        assert "confidence_interval" in result
        assert "lower" in result["confidence_interval"]
        assert "upper" in result["confidence_interval"]
    
    def test_predict_time_to_compromise(self):
        """Test time to compromise prediction."""
        predictor = RiskPredictor(n_estimators=10)
        
        # Train
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        predictor.train(X, y_compromised, y_time, verbose=0)
        
        # Predict
        features = np.random.rand(46).astype(np.float32)
        result = predictor.predict_time_to_compromise(features)
        
        assert "prediction" in result
    
    def test_predict_time_with_confidence(self):
        """Test time prediction with confidence interval."""
        predictor = RiskPredictor(n_estimators=10)
        
        # Train
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        predictor.train(X, y_compromised, y_time, verbose=0)
        
        # Predict with confidence
        features = np.random.rand(46).astype(np.float32)
        result = predictor.predict_time_to_compromise(features, return_confidence=True)
        
        assert "confidence_interval" in result
        assert result["confidence_interval"]["lower"] >= 0
    
    def test_full_predict(self):
        """Test full prediction."""
        predictor = RiskPredictor(n_estimators=10)
        
        # Train
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        predictor.train(X, y_compromised, y_time, verbose=0)
        
        # Full predict
        result = predictor.predict(
            network_config={"nodes": []},
            attacker_profile={"skill_level": 0.5},
        )
        
        assert "will_be_compromised" in result
        assert "compromise_probability" in result
        assert "time_to_compromise" in result
    
    def test_save_load(self):
        """Test model save and load."""
        predictor = RiskPredictor(n_estimators=10)
        
        # Train
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        predictor.train(X, y_compromised, y_time, verbose=0)
        
        # Save
        with tempfile.NamedTemporaryFile(suffix=".pkl", delete=False) as f:
            model_path = f.name
        
        try:
            predictor.save(model_path)
            assert os.path.exists(model_path)
            
            # Load
            predictor2 = RiskPredictor()
            predictor2.load(model_path)
            
            assert predictor2.is_trained
        finally:
            if os.path.exists(model_path):
                os.remove(model_path)
    
    def test_feature_importance(self):
        """Test feature importance extraction."""
        predictor = RiskPredictor(n_estimators=10)
        
        # Train
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        predictor.train(X, y_compromised, y_time, verbose=0)
        
        importance = predictor.get_feature_importance()
        
        assert "classifier" in importance
        assert "regressor" in importance
        assert len(importance["classifier"]) == 46
    
    def test_untrained_predict(self):
        """Test prediction fails on untrained model."""
        predictor = RiskPredictor()
        
        features = np.random.rand(46).astype(np.float32)
        
        with pytest.raises(ValueError):
            predictor.predict_compromised(features)
    
    def test_batch_prediction(self):
        """Test batch prediction."""
        predictor = RiskPredictor(n_estimators=10)
        
        # Train
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        predictor.train(X, y_compromised, y_time, verbose=0)
        
        # Batch predict
        features = np.random.rand(5, 46).astype(np.float32)
        result = predictor.predict_compromised(features)
        
        assert "prediction" in result
    
    def test_cross_validation(self):
        """Test cross-validation during training."""
        predictor = RiskPredictor(n_estimators=10)
        
        X = np.random.rand(100, 46).astype(np.float32)
        y_compromised = np.random.randint(0, 2, 100)
        y_time = np.random.rand(100) * 100
        
        results = predictor.train(X, y_compromised, y_time, cv=5, verbose=0)
        
        assert "classifier_cv_mean" in results
        assert "classifier_cv_std" in results


class TestSyntheticData:
    """Tests for synthetic data generation."""
    
    def test_generate_synthetic_data(self):
        """Test synthetic data generation."""
        data = generate_synthetic_training_data(n_samples=100)
        
        assert len(data) == 100
        assert "network_config" in data[0]
        assert "attacker_profile" in data[0]
        assert "compromised" in data[0]
        assert "time_to_compromise" in data[0]
    
    def test_synthetic_data_features(self):
        """Test synthetic data has all required features."""
        data = generate_synthetic_training_data(n_samples=10)
        
        for item in data:
            network = item["network_config"]
            attacker = item["attacker_profile"]
            
            assert "nodes" in network
            assert "skill_level" in attacker
            assert "resources" in attacker
