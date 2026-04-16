"""
RiskPredictor - Random Forest based risk prediction for cyber attacks.

This module provides:
- Random Forest classifier for binary compromise prediction
- Random Forest regressor for time-to-compromise prediction
- Feature extraction (46 features)
- Confidence intervals using bootstrap
"""

from __future__ import annotations

import os
import pickle
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler


class RiskPredictor:
    """
    Risk prediction model using Random Forest.
    
    Provides:
    - Binary classification: will the network be compromised?
    - Regression: how many steps to compromise?
    - Confidence intervals for predictions
    
    Feature dimensions: 46
    - Network features: 24 (node status)
    - Attacker features: 10
    - Historical features: 8
    - Human factor features: 4
    """
    
    FEATURE_DIM = 46
    NETWORK_FEATURES = 24
    ATTACKER_FEATURES = 10
    HISTORICAL_FEATURES = 8
    HUMAN_FACTOR_FEATURES = 4
    
    def __init__(
        self,
        n_estimators: int = 100,
        max_depth: Optional[int] = 10,
        random_state: int = 42,
        n_jobs: int = -1,
    ):
        """
        Initialize the risk predictor.
        
        Args:
            n_estimators: Number of trees in the forest
            max_depth: Maximum depth of trees
            random_state: Random seed
            n_jobs: Number of parallel jobs
        """
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.random_state = random_state
        self.n_jobs = n_jobs
        
        # Create classifier for binary prediction
        self.classifier = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            n_jobs=n_jobs,
        )
        
        # Create regressor for time-to-compromise
        self.regressor = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            n_jobs=n_jobs,
        )
        
        # Feature scaler
        self.scaler = StandardScaler()
        
        # Training state
        self.is_trained = False
        self.feature_importances_: Optional[np.ndarray] = None
    
    def extract_features(
        self,
        network_config: Dict[str, Any],
        attacker_profile: Dict[str, Any],
        historical_metrics: Optional[Dict[str, Any]] = None,
        human_factor_scores: Optional[Dict[str, Any]] = None,
    ) -> np.ndarray:
        """
        Extract features from input data.
        
        Args:
            network_config: Network configuration (nodes, edges, etc.)
            attacker_profile: Attacker profile (skill, resources, etc.)
            historical_metrics: Historical attack metrics
            human_factor_scores: Human factor scores
            
        Returns:
            Feature vector (46 dimensions)
        """
        features = np.zeros(self.FEATURE_DIM, dtype=np.float32)
        
        # Network features (24)
        network_nodes = network_config.get("nodes", [])
        for i, node in enumerate(network_nodes[:self.NETWORK_FEATURES]):
            if isinstance(node, dict):
                # Node is compromised
                features[i] = node.get("compromised", 0)
            else:
                features[i] = 0
        
        # Fill remaining network features with 0
        features[len(network_nodes):self.NETWORK_FEATURES] = 0
        
        # Attacker features (10)
        attacker_idx = self.NETWORK_FEATURES
        features[attacker_idx + 0] = attacker_profile.get("skill_level", 0.5)
        features[attacker_idx + 1] = attacker_profile.get("resources", 0.5)
        features[attacker_idx + 2] = attacker_profile.get("persistence", 0.5)
        features[attacker_idx + 3] = attacker_profile.get("stealth", 0.5)
        features[attacker_idx + 4] = attacker_profile.get("experience", 0.5)
        features[attacker_idx + 5] = attacker_profile.get("tools_available", 0.5)
        features[attacker_idx + 6] = attacker_profile.get("motivation", 0.5)
        features[attacker_idx + 7] = attacker_profile.get("patience", 0.5)
        features[attacker_idx + 8] = attacker_profile.get("knowledge", 0.5)
        features[attacker_idx + 9] = attacker_profile.get("adaptability", 0.5)
        
        # Historical features (8)
        hist_idx = self.NETWORK_FEATURES + self.ATTACKER_FEATURES
        if historical_metrics:
            features[hist_idx + 0] = historical_metrics.get("avg_steps_to_impact", 50) / 100
            features[hist_idx + 1] = historical_metrics.get("success_rate", 0.5)
            features[hist_idx + 2] = historical_metrics.get("detection_rate", 0.5)
            features[hist_idx + 3] = historical_metrics.get("avg_compromised_nodes", 5) / 24
            features[hist_idx + 4] = historical_metrics.get("avg_time_to_first_compromise", 10) / 50
            features[hist_idx + 5] = historical_metrics.get("detection_rate_last_10", 0.5)
            features[hist_idx + 6] = historical_metrics.get("avg_stages_advanced", 3) / 14
            features[hist_idx + 7] = historical_metrics.get("success_rate_last_10", 0.5)
        else:
            # Default values
            features[hist_idx + 0] = 0.5
            features[hist_idx + 1] = 0.5
            features[hist_idx + 2] = 0.5
            features[hist_idx + 3] = 0.2
            features[hist_idx + 4] = 0.2
            features[hist_idx + 5] = 0.5
            features[hist_idx + 6] = 0.2
            features[hist_idx + 7] = 0.5
        
        # Human factor features (4)
        hf_idx = self.NETWORK_FEATURES + self.ATTACKER_FEATURES + self.HISTORICAL_FEATURES
        if human_factor_scores:
            features[hf_idx + 0] = human_factor_scores.get("phishing_susceptibility", 0.5)
            features[hf_idx + 1] = human_factor_scores.get("security_awareness", 0.5)
            features[hf_idx + 2] = human_factor_scores.get("insider_risk", 0.5)
            features[hf_idx + 3] = human_factor_scores.get("social_engineering_vulnerability", 0.5)
        else:
            # Default values
            features[hf_idx + 0] = 0.5
            features[hf_idx + 1] = 0.5
            features[hf_idx + 2] = 0.5
            features[hf_idx + 3] = 0.5
        
        return features
    
    def train(
        self,
        X: np.ndarray,
        y_compromised: np.ndarray,
        y_time_to_compromise: np.ndarray,
        test_size: float = 0.2,
        cv: int = 5,
        verbose: int = 1,
    ) -> Dict[str, Any]:
        """
        Train the risk prediction models.
        
        Args:
            X: Feature matrix (n_samples, 46)
            y_compromised: Binary labels (compromised or not)
            y_time_to_compromise: Time steps to compromise
            test_size: Test set fraction
            cv: Number of cross-validation folds
            verbose: Verbosity level
            
        Returns:
            Training results
        """
        if verbose > 0:
            print("Training risk prediction models...")
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Split data
        X_train, X_test, y_comp_train, y_comp_test, y_time_train, y_time_test = train_test_split(
            X_scaled, y_compromised, y_time_to_compromise,
            test_size=test_size,
            random_state=self.random_state,
        )
        
        # Train classifier
        if verbose > 0:
            print("Training classifier...")
        self.classifier.fit(X_train, y_comp_train)
        
        # Cross-validation for classifier
        cv_scores = cross_val_score(
            self.classifier, X_scaled, y_compromised,
            cv=cv, scoring="accuracy"
        )
        
        # Train regressor
        if verbose > 0:
            print("Training regressor...")
        self.regressor.fit(X_train, y_time_train)
        
        # Get feature importances
        self.feature_importances_ = self.classifier.feature_importances_
        
        # Evaluate on test set
        classifier_score = self.classifier.score(X_test, y_comp_test)
        regressor_score = self.regressor.score(X_test, y_time_test)
        
        self.is_trained = True
        
        results = {
            "classifier_accuracy": classifier_score,
            "classifier_cv_mean": cv_scores.mean(),
            "classifier_cv_std": cv_scores.std(),
            "regressor_r2": regressor_score,
            "test_size": test_size,
            "cv_folds": cv,
        }
        
        if verbose > 0:
            print(f"Classifier accuracy: {classifier_score:.3f}")
            print(f"Classifier CV: {cv_scores.mean():.3f} (+/- {cv_scores.std():.3f})")
            print(f"Regressor R2: {regressor_score:.3f}")
        
        return results
    
    def train_from_simulation_data(
        self,
        simulation_data: List[Dict[str, Any]],
        verbose: int = 1,
    ) -> Dict[str, Any]:
        """
        Train from simulation data.
        
        Args:
            simulation_data: List of simulation results
            verbose: Verbosity level
            
        Returns:
            Training results
        """
        # Extract features and labels
        X = []
        y_compromised = []
        y_time_to_compromise = []
        
        for data in simulation_data:
            features = self.extract_features(
                network_config=data.get("network_config", {}),
                attacker_profile=data.get("attacker_profile", {}),
                historical_metrics=data.get("historical_metrics"),
                human_factor_scores=data.get("human_factor_scores"),
            )
            X.append(features)
            y_compromised.append(data.get("compromised", 0))
            y_time_to_compromise.append(data.get("time_to_compromise", 50))
        
        X = np.array(X)
        y_compromised = np.array(y_compromised)
        y_time_to_compromise = np.array(y_time_to_compromise)
        
        return self.train(X, y_compromised, y_time_to_compromise, verbose=verbose)
    
    def predict_compromised(
        self,
        features: np.ndarray,
        return_confidence: bool = True,
    ) -> Dict[str, Any]:
        """
        Predict compromise probability.
        
        Args:
            features: Feature vector (46,) or (n_samples, 46)
            return_confidence: Whether to return confidence interval
            
        Returns:
            Prediction results with confidence interval
        """
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        # Ensure 2D array
        if features.ndim == 1:
            features = features.reshape(1, -1)
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Predict
        proba = self.classifier.predict_proba(features_scaled)
        prediction = self.classifier.predict(features_scaled)
        
        result = {
            "prediction": int(prediction[0]),
            "probability": float(proba[0, 1]),  # Probability of class 1
        }
        
        if return_confidence:
            # Bootstrap confidence interval
            if features.shape[0] == 1:
                # Use tree predictions for confidence
                tree_predictions = np.array([
                    tree.predict_proba(features_scaled)[:, 1]
                    for tree in self.classifier.estimators_
                ])
                
                ci_lower = np.percentile(tree_predictions, 5)
                ci_upper = np.percentile(tree_predictions, 95)
                
                result["confidence_interval"] = {
                    "lower": float(ci_lower),
                    "upper": float(ci_upper),
                }
        
        return result
    
    def predict_time_to_compromise(
        self,
        features: np.ndarray,
        return_confidence: bool = True,
    ) -> Dict[str, Any]:
        """
        Predict time to compromise.
        
        Args:
            features: Feature vector (46,) or (n_samples, 46)
            return_confidence: Whether to return confidence interval
            
        Returns:
            Prediction results with confidence interval
        """
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        # Ensure 2D array
        if features.ndim == 1:
            features = features.reshape(1, -1)
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Predict
        prediction = self.regressor.predict(features_scaled)
        
        result = {
            "prediction": float(prediction[0]),
        }
        
        if return_confidence:
            # Bootstrap confidence interval
            if features.shape[0] == 1:
                tree_predictions = np.array([
                    tree.predict(features_scaled)[0]
                    for tree in self.regressor.estimators_
                ])
                
                ci_lower = np.percentile(tree_predictions, 5)
                ci_upper = np.percentile(tree_predictions, 95)
                
                result["confidence_interval"] = {
                    "lower": float(max(0, ci_lower)),  # Time can't be negative
                    "upper": float(ci_upper),
                }
        
        return result
    
    def predict(
        self,
        network_config: Dict[str, Any],
        attacker_profile: Dict[str, Any],
        historical_metrics: Optional[Dict[str, Any]] = None,
        human_factor_scores: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Full prediction combining both classifier and regressor.
        
        Args:
            network_config: Network configuration
            attacker_profile: Attacker profile
            historical_metrics: Historical metrics
            human_factor_scores: Human factor scores
            
        Returns:
            Complete prediction results
        """
        # Extract features
        features = self.extract_features(
            network_config=network_config,
            attacker_profile=attacker_profile,
            historical_metrics=historical_metrics,
            human_factor_scores=human_factor_scores,
        )
        
        # Get predictions
        compromised_result = self.predict_compromised(features)
        time_result = self.predict_time_to_compromise(features)
        
        return {
            "will_be_compromised": bool(compromised_result["prediction"]),
            "compromise_probability": compromised_result["probability"],
            "compromise_confidence": compromised_result.get("confidence_interval"),
            "time_to_compromise": time_result["prediction"],
            "time_confidence": time_result.get("confidence_interval"),
        }
    
    def get_feature_importance(self) -> Dict[str, np.ndarray]:
        """Get feature importance scores."""
        if not self.is_trained:
            raise ValueError("Model not trained.")
        
        return {
            "classifier": self.classifier.feature_importances_,
            "regressor": self.regressor.feature_importances_,
        }
    
    def save(self, path: str) -> None:
        """Save the models to disk."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, "wb") as f:
            pickle.dump({
                "classifier": self.classifier,
                "regressor": self.regressor,
                "scaler": self.scaler,
                "feature_importances": self.feature_importances_,
                "is_trained": self.is_trained,
                "config": {
                    "n_estimators": self.n_estimators,
                    "max_depth": self.max_depth,
                    "random_state": self.random_state,
                }
            }, f)
        
        print(f"Model saved to {path}")
    
    def load(self, path: str) -> None:
        """Load the models from disk."""
        with open(path, "rb") as f:
            data = pickle.load(f)
        
        self.classifier = data["classifier"]
        self.regressor = data["regressor"]
        self.scaler = data["scaler"]
        self.feature_importances_ = data.get("feature_importances")
        self.is_trained = data.get("is_trained", True)
        
        # Restore config
        config = data.get("config", {})
        self.n_estimators = config.get("n_estimators", 100)
        self.max_depth = config.get("max_depth", 10)
        self.random_state = config.get("random_state", 42)
        
        print(f"Model loaded from {path}")


def generate_synthetic_training_data(n_samples: int = 1000) -> List[Dict[str, Any]]:
    """Generate synthetic training data for risk prediction."""
    import random
    
    data = []
    
    for _ in range(n_samples):
        # Random network config
        n_nodes = random.randint(10, 24)
        compromised_nodes = random.randint(0, n_nodes)
        
        network_config = {
            "nodes": [
                {"hostname": f"node_{i}", "compromised": i < compromised_nodes}
                for i in range(n_nodes)
            ]
        }
        
        # Random attacker profile
        attacker_profile = {
            "skill_level": random.random(),
            "resources": random.random(),
            "persistence": random.random(),
            "stealth": random.random(),
            "experience": random.random(),
            "tools_available": random.random(),
            "motivation": random.random(),
            "patience": random.random(),
            "knowledge": random.random(),
            "adaptability": random.random(),
        }
        
        # Determine if compromised based on attacker profile
        threat_score = (
            attacker_profile["skill_level"] * 0.3 +
            attacker_profile["resources"] * 0.2 +
            attacker_profile["persistence"] * 0.2 +
            (1 - attacker_profile["stealth"]) * 0.3
        )
        
        compromised = 1 if threat_score > 0.5 and compromised_nodes > 0 else 0
        
        # Time to compromise based on skills and nodes
        if compromised:
            time_to_compromise = int((1 - threat_score) * 50 + random.randint(1, 20))
        else:
            time_to_compromise = random.randint(50, 100)
        
        data.append({
            "network_config": network_config,
            "attacker_profile": attacker_profile,
            "historical_metrics": {
                "avg_steps_to_impact": random.randint(20, 80),
                "success_rate": random.random(),
                "detection_rate": random.random(),
                "avg_compromised_nodes": random.randint(1, 20),
            },
            "human_factor_scores": {
                "phishing_susceptibility": random.random(),
                "security_awareness": random.random(),
                "insider_risk": random.random(),
                "social_engineering_vulnerability": random.random(),
            },
            "compromised": compromised,
            "time_to_compromise": time_to_compromise,
        })
    
    return data
