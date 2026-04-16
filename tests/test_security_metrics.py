"""
Tests for security metrics module.
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import MagicMock

from src.metrics.security_metrics import (
    MetricType,
    MetricPeriod,
    SecurityLevel,
    DetectionEvent,
    SecurityMetric,
    SecurityMetricsValidator,
    SecurityMetricsCalculator,
    create_detection_event_from_attempt,
)
from src.simulator.attack_state import AttackAction, AttackAttempt


class TestSecurityMetricsValidator:
    """Tests for SecurityMetricsValidator"""
    
    def test_valid_detection_rate(self):
        """Test valid detection rate values"""
        validator = SecurityMetricsValidator(
            metric_type=MetricType.DETECTION_RATE,
            value=0.75
        )
        assert validator.value == 0.75
    
    def test_detection_rate_out_of_range(self):
        """Test detection rate out of range"""
        with pytest.raises(ValueError):
            SecurityMetricsValidator(
                metric_type=MetricType.DETECTION_RATE,
                value=1.5
            )
    
    def test_valid_risk_score(self):
        """Test valid risk score values"""
        validator = SecurityMetricsValidator(
            metric_type=MetricType.RISK_SCORE,
            value=50.0
        )
        assert validator.value == 50.0
    
    def test_risk_score_out_of_range(self):
        """Test risk score out of range"""
        with pytest.raises(ValueError):
            SecurityMetricsValidator(
                metric_type=MetricType.RISK_SCORE,
                value=150.0
            )
    
    def test_valid_mttd(self):
        """Test valid MTTD values"""
        validator = SecurityMetricsValidator(
            metric_type=MetricType.MTTD,
            value=300.0
        )
        assert validator.value == 300.0
    
    def test_negative_mttd(self):
        """Test negative MTTD raises error"""
        with pytest.raises(ValueError):
            SecurityMetricsValidator(
                metric_type=MetricType.MTTD,
                value=-10.0
            )


def create_mock_attempt(stage: str, technique: str, success: bool, detected: bool, minutes_ago: int = 0) -> AttackAttempt:
    """Helper to create mock attack attempts"""
    action = AttackAction(
        stage=stage,
        technique=technique,
        source_node="attacker",
        target_node="web_server",
        expected_score=0.8
    )
    
    return AttackAttempt(
        action=action,
        success=success,
        detected=detected,
        time_taken=1.5,
        timestamp=datetime.now() - timedelta(minutes=minutes_ago)
    )


class TestSecurityMetricsCalculator:
    """Tests for SecurityMetricsCalculator"""
    
    @pytest.fixture
    def calculator(self):
        """Create calculator instance"""
        return SecurityMetricsCalculator()
    
    def test_empty_calculator_mttd(self, calculator):
        """Test MTTD with no data"""
        assert calculator.calculate_mttd() == 0.0
    
    def test_empty_calculator_detection_rate(self, calculator):
        """Test detection rate with no data"""
        assert calculator.calculate_detection_rate() == 0.0
    
    def test_detection_rate_with_attempts(self, calculator):
        """Test detection rate calculation"""
        # Add 2 attempts, 1 detected
        attempt1 = create_mock_attempt("RECONNAISSANCE", "T1595", True, True, 60)
        attempt2 = create_mock_attempt("INITIAL_ACCESS", "T1566", True, False, 30)
        
        calculator.add_attempt(attempt1)
        calculator.add_attempt(attempt2)
        
        # 1 out of 2 detected = 0.5
        assert calculator.calculate_detection_rate() == 0.5
    
    def test_attack_success_rate(self, calculator):
        """Test attack success rate"""
        attempt1 = create_mock_attempt("RECONNAISSANCE", "T1595", True, True, 60)
        attempt2 = create_mock_attempt("INITIAL_ACCESS", "T1566", False, True, 30)
        
        calculator.add_attempt(attempt1)
        calculator.add_attempt(attempt2)
        
        # 1 out of 2 successful = 0.5
        assert calculator.calculate_attack_success_rate() == 0.5
    
    def test_risk_score_calculation(self, calculator):
        """Test risk score calculation"""
        # Add 1 successful and detected attempt = 0 risk
        attempt = create_mock_attempt("RECONNAISSANCE", "T1595", True, True, 60)
        calculator.add_attempt(attempt)
        
        # With 100% detection and 100% success, risk should be 0
        risk = calculator.calculate_risk_score()
        assert risk == 0.0
    
    def test_risk_score_with_undetected_attack(self, calculator):
        """Test risk score with undetected successful attack"""
        # Successful but undetected attack = high risk
        attempt = create_mock_attempt("INITIAL_ACCESS", "T1566", True, False, 30)
        calculator.add_attempt(attempt)
        
        # 0% detection * 100% success * 100 = 100 risk
        risk = calculator.calculate_risk_score()
        assert risk == 100.0
    
    def test_coverage_calculation(self, calculator):
        """Test coverage calculation"""
        # No attempts = no coverage
        assert calculator.calculate_coverage() == 0.0
    
    def test_coverage_with_attempts(self, calculator):
        """Test coverage with attempts"""
        attempt1 = create_mock_attempt("RECONNAISSANCE", "T1595", True, True, 60)
        attempt2 = create_mock_attempt("INITIAL_ACCESS", "T1566", True, True, 30)
        
        calculator.add_attempt(attempt1)
        calculator.add_attempt(attempt2)
        
        # Both stages have detection
        coverage = calculator.calculate_coverage()
        assert coverage > 0
    
    def test_security_level_critical(self, calculator):
        """Test critical security level with high risk"""
        # Undetected successful attack = critical
        attempt = create_mock_attempt("INITIAL_ACCESS", "T1566", True, False, 30)
        calculator.add_attempt(attempt)
        
        level = calculator.get_security_level()
        assert level == SecurityLevel.CRITICAL
    
    def test_security_level_minimal(self, calculator):
        """Test minimal security level with low risk"""
        # Detected attack = minimal (good) security level
        attempt = create_mock_attempt("INITIAL_ACCESS", "T1566", True, True, 30)
        calculator.add_attempt(attempt)
        
        level = calculator.get_security_level()
        assert level == SecurityLevel.MINIMAL
    
    def test_validate_metrics_empty(self, calculator):
        """Test validation with empty data"""
        errors = calculator.validate_metrics()
        # Should have no errors
        assert errors == []
    
    def test_validate_metrics_with_data(self, calculator):
        """Test validation with valid data"""
        attempt = create_mock_attempt("INITIAL_ACCESS", "T1566", True, True, 30)
        calculator.add_attempt(attempt)
        
        errors = calculator.validate_metrics()
        assert errors == []


class TestDetectionEvent:
    """Tests for DetectionEvent"""
    
    def test_create_detection_event(self):
        """Test detection event creation"""
        event = DetectionEvent(
            attempt_id="test_001",
            stage="RECONNAISSANCE",
            technique="T1595",
            detected_at=datetime.now(),
            attack_start_time=datetime.now() - timedelta(minutes=5),
            response_time=timedelta(minutes=5),
            detection_method="ids"
        )
        
        assert event.attempt_id == "test_001"
        assert event.stage == "RECONNAISSANCE"
        assert event.response_time == timedelta(minutes=5)
    
    def test_detection_event_optional_fields(self):
        """Test detection event with optional fields"""
        event = DetectionEvent(
            attempt_id="test_002",
            stage="INITIAL_ACCESS",
            technique="T1566",
            detected_at=datetime.now(),
            attack_start_time=datetime.now()
        )
        
        assert event.response_time is None
        assert event.detection_method == "unknown"
        assert event.false_positive is False


class TestSecurityMetric:
    """Tests for SecurityMetric"""
    
    def test_metric_validate_value_detection_rate(self):
        """Test metric validation for detection rate"""
        metric = SecurityMetric(
            metric_type=MetricType.DETECTION_RATE,
            value=0.5
        )
        assert metric.validate_value() is True
    
    def test_metric_validate_value_out_of_range(self):
        """Test metric validation for out of range"""
        metric = SecurityMetric(
            metric_type=MetricType.DETECTION_RATE,
            value=1.5
        )
        assert metric.validate_value() is False
    
    def test_metric_validate_value_risk_score(self):
        """Test metric validation for risk score"""
        metric = SecurityMetric(
            metric_type=MetricType.RISK_SCORE,
            value=75.0
        )
        assert metric.validate_value() is True
    
    def test_metric_validate_value_risk_score_out_of_range(self):
        """Test risk score out of range"""
        metric = SecurityMetric(
            metric_type=MetricType.RISK_SCORE,
            value=150.0
        )
        assert metric.validate_value() is False


class TestCreateDetectionEventFromAttempt:
    """Tests for create_detection_event_from_attempt"""
    
    def test_create_from_attempt_detected(self):
        """Test creating detection event from detected attempt"""
        action = AttackAction(
            stage="RECONNAISSANCE",
            technique="T1595",
            source_node="attacker",
            target_node="web_server",
            expected_score=0.8
        )
        
        attempt = AttackAttempt(
            action=action,
            success=True,
            detected=True,
            time_taken=1.5,
            timestamp=datetime.now() - timedelta(minutes=10)
        )
        
        event = create_detection_event_from_attempt(
            attempt=attempt,
            detected=True,
            detection_method="siem"
        )
        
        assert event.stage == "RECONNAISSANCE"
        assert event.detection_method == "siem"
        assert event.response_time is not None
    
    def test_create_from_attempt_not_detected(self):
        """Test creating detection event from undetected attempt"""
        action = AttackAction(
            stage="INITIAL_ACCESS",
            technique="T1566",
            source_node="attacker",
            target_node="server",
            expected_score=0.7
        )
        
        attempt = AttackAttempt(
            action=action,
            success=True,
            detected=False,
            time_taken=2.0,
            timestamp=datetime.now() - timedelta(hours=1)
        )
        
        event = create_detection_event_from_attempt(
            attempt=attempt,
            detected=False
        )
        
        assert event.stage == "INITIAL_ACCESS"
        assert event.response_time is None


class TestCalculateAllMetrics:
    """Tests for calculate_all_metrics"""
    
    def test_calculate_all_metrics(self):
        """Test calculating all metrics at once"""
        calculator = SecurityMetricsCalculator()
        
        # Add some attempts
        attempt1 = create_mock_attempt("RECONNAISSANCE", "T1595", True, True, 60)
        attempt2 = create_mock_attempt("INITIAL_ACCESS", "T1566", True, True, 30)
        
        calculator.add_attempt(attempt1)
        calculator.add_attempt(attempt2)
        
        metrics = calculator.calculate_all_metrics()
        
        assert "mttd" in metrics
        assert "detection_rate" in metrics
        assert "risk_score" in metrics
        assert "security_level" in metrics
        
        # Detection rate should be 1.0 (both detected)
        assert metrics["detection_rate"].value == 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
