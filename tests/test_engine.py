"""
Tests for SimulationEngine in src/simulator/engine.py
"""

import pytest
import time
from datetime import datetime
from typing import List

from src.simulator.engine import SimulationEngine, SimulationResult
from src.models.network import Network
from src.models.node import Node, Vulnerability
from src.models.edge import Edge


def create_test_network() -> Network:
    """Create a simple test network"""
    nodes = [
        Node(
            hostname="gateway",
            ip_address="10.0.0.1",
            operating_system="Linux",
            security_controls=["firewall"],
            vulnerabilities=[]
        ),
        Node(
            hostname="web_server",
            ip_address="10.0.1.10",
            operating_system="Linux",
            security_controls=["waf"],
            vulnerabilities=[
                Vulnerability(cve_id="CVE-2023-1234", cvss_score=7.5, patched=False)
            ]
        ),
        Node(
            hostname="database",
            ip_address="10.0.2.10",
            operating_system="Linux",
            security_controls=["encryption"],
            vulnerabilities=[
                Vulnerability(cve_id="CVE-2023-5678", cvss_score=9.0, patched=False)
            ]
        ),
    ]
    
    edges = [
        Edge(source="gateway", destination="web_server"),
        Edge(source="web_server", destination="database"),
    ]
    
    return Network(nodes=nodes, edges=edges)


def create_test_attacker_profile() -> dict:
    """Create a test attacker profile"""
    return {
        "skill": "expert",
        "skill_level": "expert",
        "stealth": 0.6,
        "learning_rate": 0.3,
        "exploration_rate": 0.1,
        "available_techniques": ["T1566", "T1078", "T1059"],
        "target_priorities": {
            "database": 1.0,
            "web_server": 0.8
        },
        "weights": {
            "success": 0.3,
            "stealth": 0.2,
            "target_priority": 0.35,
            "learning": 0.15
        }
    }


class TestSimulationEngine:
    """Tests for SimulationEngine"""
    
    @pytest.fixture
    def engine(self):
        """Create a simulation engine"""
        network = create_test_network()
        profile = create_test_attacker_profile()
        return SimulationEngine(network=network, attacker_profile=profile)
    
    def test_engine_single_simulation(self, engine):
        """Test single simulation run works"""
        result = engine.run_single_simulation(seed=42)
        
        assert isinstance(result, SimulationResult)
        assert result.seed == 42
        assert result.run_id == 1
        assert isinstance(result.success, bool)
        assert result.time_to_compromise >= 0
        assert isinstance(result.detected, bool)
        assert isinstance(result.attack_path, list)
        assert isinstance(result.compromised_nodes, list)
    
    def test_engine_single_simulation_reproducibility(self, engine):
        """Test that same seed produces same results"""
        result1 = engine.run_single_simulation(seed=100)
        result2 = engine.run_single_simulation(seed=100)
        
        # Same seed should give same results (same success/failure)
        assert result1.success == result2.success
    
    def test_engine_monte_carlo(self, engine):
        """Test Monte Carlo simulation completes in reasonable time"""
        start_time = time.time()
        results = engine.run_monte_carlo(n_runs=100, base_seed=42)
        elapsed = time.time() - start_time
        
        assert len(results) == 100
        assert elapsed < 10.0  # Should complete in less than 10 seconds
        
        # Check all results are valid
        for result in results:
            assert isinstance(result, SimulationResult)
            assert result.time_to_compromise >= 0
    
    def test_engine_monte_carlo_different_seeds(self, engine):
        """Test Monte Carlo with different seeds produces different results"""
        results1 = engine.run_monte_carlo(n_runs=10, base_seed=42)
        results2 = engine.run_monte_carlo(n_runs=10, base_seed=99)
        
        # Different seeds should produce different results
        times1 = [r.time_to_compromise for r in results1]
        times2 = [r.time_to_compromise for r in results2]
        
        # At least some should be different
        assert times1 != times2
    
    def test_attack_path_valid(self, engine):
        """Test attack path follows valid structure"""
        result = engine.run_single_simulation(seed=42)
        
        # Path should be a list of hostnames
        assert isinstance(result.attack_path, list)
        
        # If attack was successful, path should not be empty
        if result.success:
            assert len(result.attack_path) > 0
    
    def test_results_export(self, engine, tmp_path):
        """Test JSON export of results"""
        import json
        
        results = engine.run_monte_carlo(n_runs=5, base_seed=42)
        
        # Create export data
        export_data = {
            'n_runs': 5,
            'seed': 42,
            'results': [
                {
                    'run_id': r.run_id,
                    'seed': r.seed,
                    'success': r.success,
                    'time_to_compromise': r.time_to_compromise,
                    'time_to_detect': r.time_to_detect,
                    'attack_path': r.attack_path,
                    'compromised_nodes': r.compromised_nodes,
                    'detected': r.detected,
                }
                for r in results
            ]
        }
        
        # Save to file
        output_file = tmp_path / "test_results.json"
        with open(output_file, 'w') as f:
            json.dump(export_data, f)
        
        # Verify file exists and is valid JSON
        assert output_file.exists()
        
        with open(output_file, 'r') as f:
            loaded_data = json.load(f)
        
        assert loaded_data['n_runs'] == 5
        assert len(loaded_data['results']) == 5
    
    def test_compromised_nodes_tracking(self, engine):
        """Test that compromised nodes are tracked correctly"""
        result = engine.run_single_simulation(seed=42)
        
        # If attack succeeded, there should be compromised nodes
        if result.success:
            assert len(result.compromised_nodes) > 0
        
        # All compromised nodes should be strings
        for node in result.compromised_nodes:
            assert isinstance(node, str)
    
    def test_detection_tracking(self, engine):
        """Test detection is tracked correctly"""
        result = engine.run_single_simulation(seed=42)
        
        # If detected, time_to_detect should be set
        if result.detected:
            assert result.time_to_detect is not None
            assert result.time_to_detect >= 0
        else:
            # If not detected, time_to_detect should be None
            assert result.time_to_detect is None
    
    def test_full_history_tracking(self, engine):
        """Test full history is tracked"""
        result = engine.run_single_simulation(seed=42)
        
        # Full history should be a list
        assert isinstance(result.full_history, list)
        
        # Each history item should have expected attributes
        for attempt in result.full_history:
            assert hasattr(attempt, 'action')
            assert hasattr(attempt, 'success')
            assert hasattr(attempt, 'detected')


class TestSimulationResult:
    """Tests for SimulationResult dataclass"""
    
    def test_result_creation(self):
        """Test creating a SimulationResult"""
        result = SimulationResult(
            run_id=1,
            seed=42,
            success=True,
            time_to_compromise=100.0,
            time_to_detect=50.0,
            attack_path=['a', 'b', 'c'],
            compromised_nodes=['b', 'c'],
            detected=True,
            full_history=[]
        )
        
        assert result.run_id == 1
        assert result.seed == 42
        assert result.success is True
        assert result.time_to_compromise == 100.0
        assert result.time_to_detect == 50.0
    
    def test_result_validation_negative_time(self):
        """Test validation catches negative time_to_compromise"""
        with pytest.raises(ValueError):
            SimulationResult(
                run_id=1,
                seed=42,
                success=True,
                time_to_compromise=-10.0,
                time_to_detect=50.0,
                attack_path=['a'],
                compromised_nodes=[],
                detected=True,
                full_history=[]
            )
    
    def test_result_validation_negative_detect_time(self):
        """Test validation catches negative time_to_detect"""
        with pytest.raises(ValueError):
            SimulationResult(
                run_id=1,
                seed=42,
                success=True,
                time_to_compromise=100.0,
                time_to_detect=-5.0,
                attack_path=['a'],
                compromised_nodes=[],
                detected=True,
                full_history=[]
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
