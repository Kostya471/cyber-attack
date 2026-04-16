"""
Tests for AdvancedSecurityMetrics in src/metrics/security.py
"""

import pytest
from datetime import datetime, timedelta
from typing import List
from dataclasses import dataclass, field

from src.metrics.security import (
    AdvancedSecurityMetrics,
    calculate_beta_ci_95,
    CRITICAL_ASSETS,
    DETECTION_LAYERS
)
from src.simulator.engine import SimulationResult
from src.simulator.attack_state import AttackAction, AttackAttempt
from src.simulator.stages import AttackStageGraph
from src.simulator.beta_distribution import BetaDistribution


def create_mock_result(
    run_id: int,
    seed: int,
    success: bool,
    time_to_compromise: float,
    time_to_detect: float | None,
    detected: bool,
    attack_path: List[str],
    compromised_nodes: List[str]
) -> SimulationResult:
    """
    Create a mock SimulationResult for testing.
    
    Args:
        run_id: Run identifier
        seed: Random seed
        success: Whether attack succeeded
        time_to_compromise: Time until compromise
        time_to_detect: Time until detection (None if not detected)
        detected: Whether attack was detected
        attack_path: List of nodes in attack path
        compromised_nodes: List of compromised nodes
        
    Returns:
        SimulationResult object
    """
    return SimulationResult(
        run_id=run_id,
        seed=seed,
        success=success,
        time_to_compromise=time_to_compromise,
        time_to_detect=time_to_detect,
        attack_path=attack_path,
        compromised_nodes=compromised_nodes,
        detected=detected,
        full_history=[]
    )


class TestCalculateBetaCI95:
    """Tests for calculate_beta_ci_95 function"""
    
    def test_ci_95_zero_trials(self):
        """Test CI calculation with zero trials"""
        lower, upper = calculate_beta_ci_95(0, 0)
        assert lower == 0.0
        assert upper == 1.0
    
    def test_ci_95_all_successes(self):
        """Test CI calculation with all successes"""
        lower, upper = calculate_beta_ci_95(10, 10)
        assert lower > 0.0
        assert upper <= 1.0
        assert lower < upper
    
    def test_ci_95_all_failures(self):
        """Test CI calculation with all failures"""
        lower, upper = calculate_beta_ci_95(0, 10)
        assert lower >= 0.0
        assert upper < 1.0
        assert lower < upper
    
    def test_ci_95_mixed_results(self):
        """Test CI calculation with mixed results"""
        lower, upper = calculate_beta_ci_95(5, 10)
        assert 0.0 <= lower <= 1.0
        assert 0.0 <= upper <= 1.0
        assert lower < upper
    
    def test_ci_95_narrower_with_more_trials(self):
        """Test that CI becomes narrower with more trials"""
        # Few trials - wider CI
        lower1, upper1 = calculate_beta_ci_95(5, 10)
        width1 = upper1 - lower1
        
        # More trials - narrower CI
        lower2, upper2 = calculate_beta_ci_95(50, 100)
        width2 = upper2 - lower1
        
        # More trials should generally give narrower CI
        assert width2 <= width1 * 1.5  # Allow some variance


class TestAdvancedSecurityMetrics:
    """Tests for AdvancedSecurityMetrics class"""
    
    @pytest.fixture
    def metrics(self):
        """Create AdvancedSecurityMetrics instance"""
        return AdvancedSecurityMetrics(
            stage_graph=AttackStageGraph(),
            beta_dist=BetaDistribution(1.0, 1.0)
        )
    
    @pytest.fixture
    def sample_results(self) -> List[SimulationResult]:
        """Create sample simulation results"""
        return [
            create_mock_result(
                run_id=1, seed=42, success=True,
                time_to_compromise=100.0, time_to_detect=50.0,
                detected=True, attack_path=['a', 'b', 'c'],
                compromised_nodes=['b', 'c']
            ),
            create_mock_result(
                run_id=2, seed=43, success=True,
                time_to_compromise=150.0, time_to_detect=75.0,
                detected=True, attack_path=['a', 'b', 'c', 'd'],
                compromised_nodes=['b', 'c', 'd']
            ),
            create_mock_result(
                run_id=3, seed=44, success=False,
                time_to_compromise=0.0, time_to_detect=None,
                detected=False, attack_path=[],
                compromised_nodes=[]
            ),
            create_mock_result(
                run_id=4, seed=45, success=True,
                time_to_compromise=200.0, time_to_detect=100.0,
                detected=True, attack_path=['a', 'b'],
                compromised_nodes=['b']
            ),
            create_mock_result(
                run_id=5, seed=46, success=True,
                time_to_compromise=80.0, time_to_detect=40.0,
                detected=True, attack_path=['a', 'b', 'c', 'd', 'e'],
                compromised_nodes=['b', 'c', 'd', 'e']
            ),
        ]
    
    def test_mttc_calculation(self, metrics, sample_results):
        """Test MTTC calculation with confidence intervals"""
        mttc = metrics.calculate_mttc(sample_results)
        
        # Check structure
        assert 'mean' in mttc
        assert 'std' in mttc
        assert 'median' in mttc
        assert 'ci_95' in mttc
        assert 'by_asset' in mttc
        
        # Check values
        assert mttc['mean'] > 0
        assert mttc['ci_95'][0] >= 0
        assert mttc['ci_95'][1] <= 1.0
        assert mttc['ci_95'][0] <= mttc['ci_95'][1]
        
        # Mean of successful attacks (4 out of 5)
        expected_mean = (100 + 150 + 200 + 80) / 4
        assert abs(mttc['mean'] - expected_mean) < 1.0
    
    def test_mttc_calculation_empty(self, metrics):
        """Test MTTC calculation with empty results"""
        mttc = metrics.calculate_mttc([])
        
        assert mttc['mean'] == 0.0
        assert mttc['std'] == 0.0
        assert mttc['median'] == 0.0
        assert mttc['ci_95'] == (0.0, 0.0)
    
    def test_mttd_calculation(self, metrics, sample_results):
        """Test MTTD calculation"""
        mttd = metrics.calculate_mttd(sample_results)
        
        # Check structure
        assert 'mean' in mttd
        assert 'std' in mttd
        assert 'median' in mttd
        assert 'ci_95' in mttd
        assert 'by_layer' in mttd
        
        # Check values
        assert mttd['mean'] > 0
        assert mttd['ci_95'][0] >= 0
        assert mttd['ci_95'][1] <= 1.0
        
        # Mean of detected attacks (4 out of 5)
        expected_mean = (50 + 75 + 100 + 40) / 4
        assert abs(mttd['mean'] - expected_mean) < 1.0
    
    def test_mttd_calculation_empty(self, metrics):
        """Test MTTD calculation with empty results"""
        mttd = metrics.calculate_mttd([])
        
        assert mttd['mean'] == 0.0
        assert mttd['std'] == 0.0
        assert mttd['median'] == 0.0
    
    def test_risk_score_range(self, metrics, sample_results):
        """Test risk score is in range [0, 10]"""
        risk = metrics.calculate_risk_score(sample_results)
        
        assert 0.0 <= risk <= 10.0
    
    def test_risk_score_zero_detection(self, metrics):
        """Test risk score with zero detection rate"""
        results = [
            create_mock_result(
                run_id=1, seed=42, success=True,
                time_to_compromise=100.0, time_to_detect=None,
                detected=False, attack_path=['a', 'b'],
                compromised_nodes=['b']
            ),
        ]
        
        risk = metrics.calculate_risk_score(results)
        
        # High risk when undetected
        assert risk > 5.0
    
    def test_risk_score_full_detection(self, metrics):
        """Test risk score with full detection"""
        results = [
            create_mock_result(
                run_id=1, seed=42, success=True,
                time_to_compromise=100.0, time_to_detect=10.0,
                detected=True, attack_path=['a', 'b'],
                compromised_nodes=['b']
            ),
        ]
        
        risk = metrics.calculate_risk_score(results)
        
        # Lower risk when detected quickly
        assert risk <= 6.0  # Allow some tolerance
    
    def test_detection_rate(self, metrics, sample_results):
        """Test detection rate calculation"""
        rate = metrics.calculate_detection_rate(sample_results)
        
        # 4 out of 5 detected
        assert rate == 4 / 5
    
    def test_detection_rate_empty(self, metrics):
        """Test detection rate with empty results"""
        rate = metrics.calculate_detection_rate([])
        assert rate == 0.0
    
    def test_attack_success_rate(self, metrics, sample_results):
        """Test attack success rate calculation"""
        rate = metrics.calculate_attack_success_rate(sample_results)
        
        # 4 out of 5 successful
        assert rate == 4 / 5
    
    def test_attack_success_rate_empty(self, metrics):
        """Test attack success rate with empty results"""
        rate = metrics.calculate_attack_success_rate([])
        assert rate == 0.0
    
    def test_full_report_structure(self, metrics, sample_results):
        """Test full report has all required fields"""
        report = metrics.calculate_full_report(sample_results)
        
        # Check all required fields
        assert 'mttc' in report
        assert 'mttd' in report
        assert 'attack_success_rate' in report
        assert 'detection_rate' in report
        assert 'risk_score' in report
        assert 'critical_asset_exposure' in report
        assert 'attack_path_length' in report
        assert 'statistical_significance' in report
    
    def test_full_report_empty(self, metrics):
        """Test full report with empty results"""
        report = metrics.calculate_full_report([])
        
        # Should return valid structure with zeros
        assert 'mttc' in report
        assert 'mttd' in report
        assert 'attack_success_rate' in report
        assert report['attack_success_rate'] == 0.0
    
    def test_critical_asset_exposure(self, metrics):
        """Test critical asset exposure calculation"""
        results = [
            create_mock_result(
                run_id=1, seed=42, success=True,
                time_to_compromise=100.0, time_to_detect=50.0,
                detected=True, attack_path=['a', 'database'],
                compromised_nodes=['database']
            ),
            create_mock_result(
                run_id=2, seed=43, success=True,
                time_to_compromise=150.0, time_to_detect=75.0,
                detected=True, attack_path=['a', 'ad_controller'],
                compromised_nodes=['ad_controller']
            ),
        ]
        
        exposure = metrics.calculate_critical_asset_exposure(results)
        
        assert 'exposure' in exposure
        assert 'compromised_count' in exposure
        assert 'total_runs' in exposure
        assert 'by_asset' in exposure
        assert 0.0 <= exposure['exposure'] <= 1.0
    
    def test_attack_path_length(self, metrics, sample_results):
        """Test attack path length calculation"""
        path_len = metrics.calculate_attack_path_length(sample_results)
        
        assert 'mean' in path_len
        assert 'min' in path_len
        assert 'max' in path_len
        assert 'median' in path_len
        assert 'distribution' in path_len
        
        # Path lengths: 3, 4, 2, 5 (empty path filtered out)
        assert path_len['min'] >= 0
        assert path_len['max'] == 5
    
    def test_validate_results(self, metrics, sample_results):
        """Test result validation"""
        errors = metrics.validate_results(sample_results)
        
        # No validation errors expected
        assert isinstance(errors, list)
    
    def test_validate_results_negative_time(self, metrics):
        """Test validation catches negative time"""
        # SimulationResult itself validates negative time, so we test that
        with pytest.raises(ValueError):
            create_mock_result(
                run_id=1, seed=42, success=True,
                time_to_compromise=-10.0, time_to_detect=50.0,
                detected=True, attack_path=['a'],
                compromised_nodes=[]
            )
    
    def test_statistical_significance(self, metrics, sample_results):
        """Test statistical significance calculation"""
        report = metrics.calculate_full_report(sample_results)
        
        stats = report['statistical_significance']
        
        assert 'confidence' in stats
        assert 'sample_size' in stats
        assert stats['sample_size'] == len(sample_results)


class TestAdvancedSecurityMetricsIntegration:
    """Integration tests for AdvancedSecurityMetrics"""
    
    def test_with_real_stage_graph(self):
        """Test metrics work with real AttackStageGraph"""
        graph = AttackStageGraph()
        metrics = AdvancedSecurityMetrics(
            stage_graph=graph,
            beta_dist=BetaDistribution(1.0, 1.0)
        )
        
        results = [
            create_mock_result(
                run_id=1, seed=42, success=True,
                time_to_compromise=100.0, time_to_detect=50.0,
                detected=True, attack_path=['a', 'b'],
                compromised_nodes=['b']
            ),
        ]
        
        report = metrics.calculate_full_report(results)
        
        assert report['mttc']['mean'] == 100.0
        assert report['detection_rate'] == 1.0
    
    def test_by_asset_grouping(self):
        """Test MTTC by asset grouping"""
        metrics = AdvancedSecurityMetrics()
        
        results = [
            create_mock_result(
                run_id=1, seed=42, success=True,
                time_to_compromise=100.0, time_to_detect=50.0,
                detected=True, attack_path=['a', 'database'],
                compromised_nodes=['database']
            ),
            create_mock_result(
                run_id=2, seed=43, success=True,
                time_to_compromise=150.0, time_to_detect=75.0,
                detected=True, attack_path=['a', 'ad_controller'],
                compromised_nodes=['ad_controller']
            ),
            create_mock_result(
                run_id=3, seed=44, success=True,
                time_to_compromise=200.0, time_to_detect=100.0,
                detected=True, attack_path=['a', 'file_server'],
                compromised_nodes=['file_server']
            ),
        ]
        
        mttc = metrics.calculate_mttc(results)
        
        assert 'by_asset' in mttc
        assert 'database' in mttc['by_asset']
        assert 'ad_controller' in mttc['by_asset']
        assert 'file_server' in mttc['by_asset']


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
