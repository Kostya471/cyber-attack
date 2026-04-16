"""Tests for human factor models.

Tests for:
- UserPersonality
- HumanBehaviorSimulator
- PhishingModel
- InsiderThreatModel
"""

import pytest
from datetime import datetime

from src.models.personality import UserPersonality
from src.human_factor.behavior import HumanBehaviorSimulator, HumanState
from src.human_factor.phishing import PhishingModel, PhishingEmail, PhishingOutcome
from src.human_factor.insider import (
    InsiderThreatModel,
    InsiderProfile,
    InsiderAttack,
    MotivationType
)


# =============================================================================
# UserPersonality Tests
# =============================================================================

class TestUserPersonality:
    """Tests for UserPersonality model."""

    def test_default_personality(self):
        """Test default personality has all traits at 0.5."""
        p = UserPersonality()
        assert p.openness == 0.5
        assert p.conscientiousness == 0.5
        assert p.security_awareness == 0.5

    def test_custom_personality(self):
        """Test custom personality with specific traits."""
        p = UserPersonality(
            security_awareness=0.9,
            click_tendency=0.1,
            curiosity=0.8
        )
        assert p.security_awareness == 0.9
        assert p.click_tendency == 0.1
        assert p.curiosity == 0.8

    def test_trait_validation_valid(self):
        """Test valid trait values pass validation."""
        p = UserPersonality(openness=0.0, security_awareness=1.0)
        assert p.openness == 0.0
        assert p.security_awareness == 1.0

    def test_trait_validation_invalid_low(self):
        """Test invalid trait value below range raises error."""
        with pytest.raises(ValueError):
            UserPersonality(openness=-0.1)

    def test_trait_validation_invalid_high(self):
        """Test invalid trait value above range raises error."""
        with pytest.raises(ValueError):
            UserPersonality(security_awareness=1.1)

    def test_to_dict(self):
        """Test serialization to dictionary."""
        p = UserPersonality(openness=0.7, security_awareness=0.8)
        d = p.to_dict()
        assert isinstance(d, dict)
        assert d["openness"] == 0.7
        assert d["security_awareness"] == 0.8

    def test_to_json(self):
        """Test serialization to JSON."""
        p = UserPersonality(openness=0.7)
        json_str = p.to_json()
        assert isinstance(json_str, str)
        assert '"openness"' in json_str

    def test_from_dict(self):
        """Test deserialization from dictionary."""
        data = {"openness": 0.6, "security_awareness": 0.7}
        p = UserPersonality.from_dict(data)
        assert p.openness == 0.6
        assert p.security_awareness == 0.7

    def test_from_json(self):
        """Test deserialization from JSON."""
        json_str = '{"openness": 0.6, "security_awareness": 0.7}'
        p = UserPersonality.from_json(json_str)
        assert p.openness == 0.6
        assert p.security_awareness == 0.7

    def test_create_security_conscious(self):
        """Test factory method for security-conscious personality."""
        p = UserPersonality.create_security_conscious()
        assert p.security_awareness >= 0.8
        assert p.click_tendency <= 0.2

    def test_create_risky_user(self):
        """Test factory method for risky user personality."""
        p = UserPersonality.create_risky_user()
        assert p.security_awareness <= 0.3
        assert p.click_tendency >= 0.7


# =============================================================================
# HumanBehaviorSimulator Tests
# =============================================================================

class TestHumanBehaviorSimulator:
    """Tests for HumanBehaviorSimulator."""

    def test_default_state(self):
        """Test default state initialization."""
        sim = HumanBehaviorSimulator()
        state = sim.update_state()
        assert isinstance(state, HumanState)
        assert 0.0 <= state.alertness <= 1.0
        assert 0.0 <= state.fatigue <= 1.0

    def test_morning_alertness_boost(self):
        """Test morning alertness boost (9-11 AM)."""
        sim = HumanBehaviorSimulator()
        # Create time at 10 AM
        morning_time = datetime(2024, 1, 1, 10, 0, 0)
        state = sim.update_state(current_time=morning_time)
        # Base alertness is 0.5, multiplied by 1.2 = 0.6
        assert state.alertness > 0.5

    def test_afternoon_fatigue(self):
        """Test afternoon fatigue (2-4 PM)."""
        sim = HumanBehaviorSimulator()
        afternoon_time = datetime(2024, 1, 1, 15, 0, 0)
        state = sim.update_state(current_time=afternoon_time)
        # Alertness should be reduced, fatigue increased
        assert state.alertness < 0.5
        assert state.fatigue > 0.5

    def test_end_of_day_compliance_drop(self):
        """Test end of day compliance drop (17+)."""
        sim = HumanBehaviorSimulator()
        evening_time = datetime(2024, 1, 1, 18, 0, 0)
        state = sim.update_state(current_time=evening_time)
        # Compliance should be reduced
        assert state.compliance < 0.5

    def test_monday_stress(self):
        """Test Monday stress increase."""
        sim = HumanBehaviorSimulator()
        # Monday at 10 AM
        monday_time = datetime(2024, 1, 1, 10, 0, 0)  # This is a Monday
        state = sim.update_state(current_time=monday_time)
        # Stress should be increased
        assert state.stress > 0.5

    def test_friday_alertness(self):
        """Test Friday alertness reduction."""
        sim = HumanBehaviorSimulator()
        # Friday at 3 PM (after morning boost, during afternoon)
        friday_time = datetime(2024, 1, 5, 15, 0, 0)  # This is a Friday at 3 PM
        state = sim.update_state(current_time=friday_time)
        # Alertness should be reduced: 0.5 * 0.85 (Friday) * 0.8 (afternoon) = 0.34
        assert state.alertness < 0.5

    def test_recent_incident_context(self):
        """Test recent incident context modifier."""
        sim = HumanBehaviorSimulator()
        # Use a time that doesn't reduce alertness (not Monday, not afternoon, not end of day)
        morning_time = datetime(2024, 1, 2, 10, 0, 0)  # Tuesday at 10 AM
        state = sim.update_state(context={"recent_incident": True}, current_time=morning_time)
        # Alertness should be increased (0.5 * 1.3 = 0.65)
        assert state.alertness > 0.5

    def test_deadline_pressure_context(self):
        """Test deadline pressure context modifier."""
        sim = HumanBehaviorSimulator()
        state = sim.update_state(context={"deadline_pressure": True})
        # Stress should be increased, compliance reduced
        assert state.stress > 0.5
        assert state.compliance < 0.5

    def test_state_clamping(self):
        """Test that state values are clamped to [0.0, 1.0]."""
        sim = HumanBehaviorSimulator()
        # Use extreme values that would push state outside range
        state = sim.update_state(context={"deadline_pressure": True})
        assert 0.0 <= state.alertness <= 1.0
        assert 0.0 <= state.fatigue <= 1.0
        assert 0.0 <= state.stress <= 1.0
        assert 0.0 <= state.compliance <= 1.0


# =============================================================================
# PhishingModel Tests
# =============================================================================

class TestPhishingModel:
    """Tests for PhishingModel."""

    def test_phishing_email_creation(self):
        """Test phishing email creation."""
        email = PhishingEmail(
            sophistication=0.8,
            sender_credibility=0.6,
            urgency=0.7,
            relevance=0.5
        )
        assert email.sophistication == 0.8
        assert email.sender_credibility == 0.6

    def test_phishing_email_validation(self):
        """Test phishing email validation."""
        with pytest.raises(ValueError):
            PhishingEmail(sophistication=1.5)

    def test_email_score_calculation(self):
        """Test email score calculation."""
        model = PhishingModel()
        email = PhishingEmail(
            sophistication=1.0,
            sender_credibility=1.0,
            urgency=1.0,
            relevance=1.0
        )
        # Score = 1.0*0.4 + 1.0*0.3 + 1.0*0.2 + 1.0*0.1 = 1.0
        score = model._calculate_email_score(email)
        assert score == pytest.approx(1.0)

    def test_personality_score_calculation(self):
        """Test personality score calculation."""
        model = PhishingModel()
        personality = UserPersonality(
            curiosity=1.0,
            security_awareness=0.0,
            authority_compliance=1.0,
            openness=1.0
        )
        email = PhishingEmail(urgency=1.0)
        # Score = 1.0*0.3 + 1.0*0.3 + 1.0*1.0*0.2 + 1.0*0.2 = 0.3 + 0.3 + 0.2 + 0.2 = 1.0
        score = model._calculate_personality_score(personality, email)
        assert score == 1.0

    def test_state_score_calculation(self):
        """Test state score calculation."""
        model = PhishingModel()
        state = HumanState(alertness=0.0, fatigue=1.0, stress=1.0)
        # Score = (1-0)*0.4 + 1.0*0.3 + 1.0*0.3 = 0.4 + 0.3 + 0.3 = 1.0
        score = model._calculate_state_score(state)
        assert score == 1.0

    def test_context_score_calculation(self):
        """Test context score calculation."""
        model = PhishingModel()
        # With deadline pressure and hour > 16
        context = {"deadline_pressure": True, "hour": 18}
        score = model._calculate_context_score(context)
        # Score = 0.2 + 0.1 = 0.3
        assert score == pytest.approx(0.3)

    def test_click_probability_calculation(self):
        """Test full click probability calculation."""
        model = PhishingModel()
        email = PhishingEmail(sophistication=0.5, sender_credibility=0.5, urgency=0.5, relevance=0.5)
        personality = UserPersonality(security_awareness=0.5, curiosity=0.5, authority_compliance=0.5, openness=0.5)
        state = HumanState(alertness=0.5, fatigue=0.5, stress=0.5)
        context = {}

        prob = model.calculate_click_probability(email, personality, state, context)
        assert 0.05 <= prob <= 0.95

    def test_click_probability_clamping(self):
        """Test click probability is clamped to [0.05, 0.95]."""
        model = PhishingModel()
        # Use extreme values
        email = PhishingEmail(sophistication=1.0, sender_credibility=1.0, urgency=1.0, relevance=1.0)
        personality = UserPersonality(security_awareness=0.0, curiosity=1.0, authority_compliance=1.0, openness=1.0)
        state = HumanState(alertness=0.0, fatigue=1.0, stress=1.0)
        context = {"deadline_pressure": True, "hour": 18}

        prob = model.calculate_click_probability(email, personality, state, context)
        assert 0.05 <= prob <= 0.95

    def test_phishing_outcome_creation(self):
        """Test phishing outcome creation."""
        outcome = PhishingOutcome(clicked=True, click_probability=0.5, trials=1)
        assert outcome.clicked is True
        assert outcome.click_probability == 0.5
        assert outcome.trials == 1

    def test_high_awareness_lower_click_rate(self):
        """Test validation: high awareness < low awareness click rate."""
        model = PhishingModel()
        email = PhishingEmail(sophistication=0.5, sender_credibility=0.5, urgency=0.5, relevance=0.5)
        state = HumanState(alertness=0.5, fatigue=0.5, stress=0.5)

        result = model.compare_awareness_levels(email, state)
        assert result["high_awareness"] < result["low_awareness"]


# =============================================================================
# InsiderThreatModel Tests
# =============================================================================

class TestInsiderThreatModel:
    """Tests for InsiderThreatModel."""

    def test_insider_profile_creation(self):
        """Test insider profile creation."""
        profile = InsiderProfile(
            motivation_type=MotivationType.FINANCIAL,
            grievance_level=0.5,
            financial_pressure=0.7,
            privileged=True
        )
        assert profile.motivation_type == MotivationType.FINANCIAL
        assert profile.financial_pressure == 0.7

    def test_detection_probability_calculation(self):
        """Test detection probability calculation."""
        model = InsiderThreatModel()
        prob = model.calculate_detection_probability(
            baseline_deviation=0.5,
            data_volume=0.5,
            time_anomaly=0.5,
            dlp_trigger=True
        )
        # P = 0.5*0.3 + 0.5*0.3 + 0.5*0.2 + 0.2 = 0.15 + 0.15 + 0.1 + 0.2 = 0.6
        assert prob == pytest.approx(0.6)

    def test_attack_probability_financial(self):
        """Test attack probability for financial motivation."""
        model = InsiderThreatModel()
        profile = InsiderProfile(
            motivation_type=MotivationType.FINANCIAL,
            financial_pressure=0.8
        )
        prob = model.calculate_attack_probability(profile)
        assert prob > 0.1

    def test_attack_probability_revenge(self):
        """Test attack probability for revenge motivation."""
        model = InsiderThreatModel()
        profile = InsiderProfile(
            motivation_type=MotivationType.REVENGE,
            grievance_level=0.9
        )
        prob = model.calculate_attack_probability(profile)
        assert prob > 0.1

    def test_data_exfiltration_simulation(self):
        """Test data exfiltration simulation."""
        model = InsiderThreatModel()
        profile = InsiderProfile(
            motivation_type=MotivationType.FINANCIAL,
            financial_pressure=0.5
        )
        attack = model.simulate_data_exfiltration(profile, 0.5)
        assert attack.attack_type == "data_exfiltration"
        assert isinstance(attack.detected, bool)

    def test_privilege_abuse_simulation(self):
        """Test privilege abuse simulation."""
        model = InsiderThreatModel()
        profile = InsiderProfile(
            motivation_type=MotivationType.REVENGE,
            privileged=True
        )
        attack = model.simulate_privilege_abuse(profile)
        assert attack.attack_type == "privilege_abuse"

    def test_privilege_abuse_non_privileged(self):
        """Test privilege abuse for non-privileged user."""
        model = InsiderThreatModel()
        profile = InsiderProfile(
            motivation_type=MotivationType.FINANCIAL,
            privileged=False
        )
        attack = model.simulate_privilege_abuse(profile)
        assert attack.detection_probability == 0.0

    def test_generate_insider_attack(self):
        """Test insider attack generation."""
        model = InsiderThreatModel()
        profile = InsiderProfile(
            motivation_type=MotivationType.FINANCIAL,
            financial_pressure=0.5
        )
        attack = model.generate_insider_attack(profile)
        assert attack.motivation == MotivationType.FINANCIAL

    def test_insider_metrics_calculation(self):
        """Test insider metrics calculation."""
        model = InsiderThreatModel()
        profile = InsiderProfile(
            motivation_type=MotivationType.FINANCIAL,
            financial_pressure=0.5
        )
        metrics = model.calculate_insider_metrics(10, profile)
        assert 0.0 <= metrics.success_rate <= 1.0
        assert 0.0 <= metrics.detection_rate <= 1.0
        assert 0.0 <= metrics.avg_damage <= 1.0

    def test_insider_vs_external_comparison(self):
        """Test insider vs external comparison."""
        model = InsiderThreatModel()
        profile = InsiderProfile(
            motivation_type=MotivationType.FINANCIAL,
            financial_pressure=0.5
        )
        result = model.compare_insider_vs_external(
            profile,
            external_success_rate=0.3,
            external_detection_rate=0.7
        )
        assert "insider_success_rate" in result
        assert "insider_detection_rate" in result
        # Insider typically has higher success and lower detection
        assert result["insider_higher_success"] is True
        assert result["insider_lower_detection"] is True
