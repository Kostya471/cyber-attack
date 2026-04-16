"""
Tests for attack planners and attacker profiles.

Tests:
- test_attack_state_creation: Создание и валидация состояния атаки
- test_base_planner_action_selection: Выбор действия базовым планировщиком
- test_adaptive_learning: Адаптивное обучение планировщика
- test_attacker_profiles_valid: Валидация JSON профилей через Pydantic
"""

import json
import os
from pathlib import Path
from typing import Dict, Any

import pytest
from pydantic import BaseModel, ValidationError, Field, field_validator

from src.simulator.attack_state import AttackState, AttackAction, AttackAttempt
from src.simulator.planner import AttackPlanner
from src.simulator.adaptive_planner import AdaptiveAttackPlanner
from src.models.network import Network
from src.models.node import Node, Vulnerability
from src.models.edge import Edge


# ============================================================================
# Pydantic модели для валидации профилей атакующих
# ============================================================================

class AttackerProfileWeights(BaseModel):
    """Веса профиля атакующего"""
    success: float = Field(..., ge=0.0, le=1.0)
    stealth: float = Field(..., ge=0.0, le=1.0)
    target_priority: float = Field(..., ge=0.0, le=1.0)
    learning: float = Field(..., ge=0.0, le=1.0)


class AttackerProfile(BaseModel):
    """Модель профиля атакующего для валидации JSON"""
    profile_id: str
    name: str
    skill_level: str = Field(..., pattern="^(novice|expert|apt|insider)$")
    stealth: float = Field(..., ge=0.0, le=1.0)
    learning_rate: float = Field(..., ge=0.0, le=1.0)
    exploration: float = Field(..., ge=0.0, le=1.0)
    available_techniques: list[str]
    weights: AttackerProfileWeights
    target_priorities: Dict[str, float] = Field(default_factory=dict)
    initial_access: bool = False

    @field_validator("available_techniques", mode="before")
    @classmethod
    def validate_technique_format(cls, v):
        """Валидация формата кода техники (T-xxxx или T-xxxx.xx)"""
        if isinstance(v, list):
            for item in v:
                if not item.startswith("T"):
                    raise ValueError(f"Technique code must start with T: {item}")
        return v


# ============================================================================
# Фикстуры (fixtures)
# ============================================================================

@pytest.fixture
def sample_network() -> Network:
    """Создание тестовой сети"""
    nodes = [
        Node(
            hostname="attacker-entry",
            ip_address="192.168.1.100",
            operating_system="Linux",
            vulnerabilities=[],
            security_controls=[]
        ),
        Node(
            hostname="web-server",
            ip_address="192.168.1.10",
            operating_system="Linux",
            vulnerabilities=[
                Vulnerability(cve_id="CVE-2023-1234", cvss_score=7.5, patched=False)
            ],
            security_controls=["firewall"]
        ),
        Node(
            hostname="database",
            ip_address="192.168.1.20",
            operating_system="Linux",
            vulnerabilities=[],
            security_controls=["encryption"]
        ),
        Node(
            hostname="ad-controller",
            ip_address="192.168.1.30",
            operating_system="Windows",
            vulnerabilities=[],
            security_controls=["mfa"]
        ),
    ]
    
    edges = [
        Edge(source="attacker-entry", destination="web-server"),
        Edge(source="web-server", destination="database"),
        Edge(source="web-server", destination="ad-controller"),
        Edge(source="database", destination="ad-controller"),
    ]
    
    return Network(nodes=nodes, edges=edges)


@pytest.fixture
def attacker_profile_novice() -> Dict[str, Any]:
    """Профиль новичка"""
    return {
        "skill": "low",
        "resources": ["basic-tools"],
        "target_preferences": [],
    }


@pytest.fixture
def attacker_profile_expert() -> Dict[str, Any]:
    """Профиль эксперта"""
    return {
        "skill": "high",
        "resources": ["metasploit", "custom-tools"],
        "target_preferences": ["database", "ad-controller"],
    }


# ============================================================================
# Тесты
# ============================================================================

def test_attack_state_creation():
    """
    Тест создания и валидации состояния атаки.
    
    Проверяет:
    - Создание AttackState с корректными параметрами
    - Добавление попыток атаки в историю
    - Обновление списка скомпрометированных узлов
    - Переход между стадиями атаки
    """
    # Создание начального состояния
    state = AttackState(
        current_stage="RECONNAISSANCE",
        current_node=None,
        compromised_nodes=[],
    )
    
    # Проверка начального состояния
    assert state.current_stage == "RECONNAISSANCE"
    assert state.current_node is None
    assert len(state.compromised_nodes) == 0
    assert len(state.history) == 0
    
    # Создание действия атаки
    action = AttackAction(
        stage="INITIAL_ACCESS",
        technique="T1566",
        source_node="attacker-entry",
        target_node="web-server",
        expected_score=0.7,
    )
    
    # Создание успешной попытки атаки
    attempt = AttackAttempt(
        action=action,
        success=True,
        detected=False,
        time_taken=1.5,
    )
    
    # Добавление попытки в историю
    state.add_attempt(attempt)
    
    # Проверка обновления состояния
    assert "web-server" in state.compromised_nodes
    assert state.current_node == "web-server"
    assert state.current_stage == "INITIAL_ACCESS"
    assert len(state.history) == 1
    
    # Создание второй попытки атаки
    action2 = AttackAction(
        stage="CREDENTIAL_ACCESS",
        technique="T1110",
        source_node="web-server",
        target_node="database",
        expected_score=0.6,
    )
    
    attempt2 = AttackAttempt(
        action=action2,
        success=True,
        detected=False,
        time_taken=2.0,
    )
    
    state.add_attempt(attempt2)
    
    # Проверка второго перехода
    assert "database" in state.compromised_nodes
    assert state.current_node == "database"
    assert len(state.history) == 2
    
    print("test_attack_state_creation: PASSED")


def test_base_planner_action_selection(sample_network):
    """
    Тест выбора действия базовым планировщиком.
    
    Проверяет:
    - Инициализацию планировщика с профилем атакующего
    - Выбор следующего действия на основе привлекательности узлов
    - Правильность формирования AttackAction
    """
    # Профиль атакующего
    profile = {
        "skill": "high",
        "resources": ["metasploit"],
        "target_preferences": [],
    }
    
    # Создание планировщика
    planner = AttackPlanner(profile)
    
    # Начальное состояние атаки
    state = AttackState(
        current_stage="INITIAL_ACCESS",
        current_node="attacker-entry",
        compromised_nodes=["attacker-entry"],
    )
    
    # Планирование следующего действия
    action = planner.plan_next_action(state, sample_network, {})
    
    # Проверка результата
    assert isinstance(action, AttackAction)
    assert action.stage == "EXECUTION"  # Следующая стадия после INITIAL_ACCESS
    assert action.technique in AttackPlanner.DEFAULT_TECHNIQUES["EXECUTION"]
    assert action.source_node == "attacker-entry"
    assert action.target_node in ["web-server", "database", "ad-controller"]
    assert 0.0 <= action.expected_score <= 1.0
    
    # Проверка валидации профиля (должен содержать 'skill')
    invalid_profile = {"resources": ["tool"]}
    with pytest.raises(ValueError, match="skill"):
        AttackPlanner(invalid_profile)
    
    print("test_base_planner_action_selection: PASSED")


def test_adaptive_learning():
    """
    Тест адаптивного обучения планировщика.
    
    Проверяет:
    - Инициализацию адаптивного планировщика
    - Обновление оценок на основе результатов попыток
    - Формулу обучения: new_rate = old_rate * (1 - α) + result * α
    - Влияние learning_rate на скорость обучения
    """
    # Профиль атакующего с параметрами обучения
    profile = {
        "skill": "high",
        "resources": ["metasploit"],
        "target_preferences": [],
    }
    
    # Создание адаптивного планировщика с известным learning_rate
    learning_rate = 0.3
    exploration_rate = 0.15
    planner = AdaptiveAttackPlanner(
        profile,
        learning_rate=learning_rate,
        exploration_rate=exploration_rate
    )
    
    # Проверка инициализации
    assert planner.learning_rate == learning_rate
    assert planner.exploration_rate == exploration_rate
    assert len(planner.learned_success_rates) == 0
    
    # Начальная оценка (должна быть 0.5 по умолчанию)
    # Ключ включает стадию: technique:target_node:stage
    key = "T1566:web-server:INITIAL_ACCESS"
    assert planner.learned_success_rates.get(key, 0.5) == 0.5
    
    # Создание успешной попытки атаки
    action = AttackAction(
        stage="INITIAL_ACCESS",
        technique="T1566",
        source_node="attacker-entry",
        target_node="web-server",
        expected_score=0.7,
    )
    
    attempt = AttackAttempt(
        action=action,
        success=True,
        detected=False,
        time_taken=1.5,
    )
    
    # Обучение на успешной попытке
    planner.update_from_result(attempt)
    
    # Проверка обновления: new_rate = 0.5 * (1 - 0.3) + 1.0 * 0.3 = 0.35 + 0.3 = 0.65
    expected_rate = 0.5 * (1 - learning_rate) + 1.0 * learning_rate
    assert key in planner.learned_success_rates
    assert abs(planner.learned_success_rates[key] - expected_rate) < 0.001
    
    # Создание неуспешной попытки атаки
    action2 = AttackAction(
        stage="INITIAL_ACCESS",
        technique="T1566",
        source_node="attacker-entry",
        target_node="database",
        expected_score=0.8,
    )
    
    attempt2 = AttackAttempt(
        action=action2,
        success=False,
        detected=True,
        time_taken=0.5,
    )
    
    # Обучение на неуспешной попытке (обнаруженная атака = неуспешная)
    planner.update_from_result(attempt2)
    
    # Проверка обновления для неуспешной попытки
    key2 = "T1566:database:INITIAL_ACCESS"
    old_rate = 0.5
    expected_rate2 = old_rate * (1 - learning_rate) + 0.0 * learning_rate
    assert key2 in planner.learned_success_rates
    assert abs(planner.learned_success_rates[key2] - expected_rate2) < 0.001
    
    # Проверка валидации параметров
    with pytest.raises(ValueError, match="learning_rate"):
        AdaptiveAttackPlanner(profile, learning_rate=1.5, exploration_rate=0.1)
    
    with pytest.raises(ValueError, match="exploration_rate"):
        AdaptiveAttackPlanner(profile, learning_rate=0.3, exploration_rate=-0.1)
    
    print("test_adaptive_learning: PASSED")


def test_attacker_profiles_valid():
    """
    Тест валидации JSON профилей атакующих через Pydantic.
    
    Проверяет:
    - Загрузку JSON файлов профилей
    - Валидацию каждого профиля через Pydantic модель
    - Соответствие параметров требованиям задачи
    """
    # Путь к директории с профилями
    configs_dir = Path("configs/attackers")
    
    # Ожидаемые профили
    expected_profiles = {
        "novice": {
            "skill_level": "novice",
            "stealth": 0.3,
            "learning_rate": 0.2,
            "exploration": 0.3,
            "target_priorities": {},
        },
        "expert": {
            "skill_level": "expert",
            "stealth": 0.6,
            "learning_rate": 0.3,
            "exploration": 0.15,
            "target_priorities": {},
        },
        "apt": {
            "skill_level": "apt",
            "stealth": 0.85,
            "learning_rate": 0.3,
            "exploration": 0.1,
            "target_priorities": {"database": 1.0, "ad_controller": 0.9},
        },
        "insider": {
            "skill_level": "insider",
            "stealth": 0.9,
            "learning_rate": 0.25,  # Из JSON файла
            "exploration": 0.05,   # Из JSON файла
            "initial_access": True,
            "target_priorities": {
                "database": 0.95,
                "ad_controller": 0.95,
                "file_server": 0.85,
                "email_server": 0.8
            },
        },
    }
    
    # Проверка каждого профиля
    for profile_name in expected_profiles.keys():
        profile_path = configs_dir / f"{profile_name}.json"
        
        # Проверка существования файла
        assert profile_path.exists(), f"Profile file not found: {profile_path}"
        
        # Загрузка JSON
        with open(profile_path, "r") as f:
            profile_data = json.load(f)
        
        # Валидация через Pydantic
        try:
            validated_profile = AttackerProfile(**profile_data)
        except ValidationError as e:
            pytest.fail(f"Profile validation failed for {profile_name}: {e}")
        
        # Проверка ожидаемых значений
        expected = expected_profiles[profile_name]
        
        assert validated_profile.skill_level == expected["skill_level"], \
            f"skill_level mismatch for {profile_name}"
        assert validated_profile.stealth == expected["stealth"], \
            f"stealth mismatch for {profile_name}"
        assert abs(validated_profile.learning_rate - expected["learning_rate"]) < 0.01, \
            f"learning_rate mismatch for {profile_name}"
        assert abs(validated_profile.exploration - expected["exploration"]) < 0.01, \
            f"exploration mismatch for {profile_name}"
        
        # Проверка target_priorities
        assert validated_profile.target_priorities == expected["target_priorities"], \
            f"target_priorities mismatch for {profile_name}"
        
        # Проверка наличия initial_access для insider
        if "initial_access" in expected:
            assert validated_profile.initial_access == expected["initial_access"], \
                f"initial_access mismatch for {profile_name}"
        
        # Проверка наличия доступных техник
        assert len(validated_profile.available_techniques) > 0, \
            f"No available techniques for {profile_name}"
        
        # Проверка формата техник
        for tech in validated_profile.available_techniques:
            assert tech.startswith("T"), \
                f"Invalid technique format: {tech}"
        
        # Проверка весов
        assert 0.0 <= validated_profile.weights.success <= 1.0
        assert 0.0 <= validated_profile.weights.stealth <= 1.0
        assert 0.0 <= validated_profile.weights.target_priority <= 1.0
        assert 0.0 <= validated_profile.weights.learning <= 1.0
        
        print(f"  Profile '{profile_name}': validated successfully")
    
    print("test_attacker_profiles_valid: PASSED")


# ============================================================================
# Запуск тестов
# ============================================================================

if __name__ == "__main__":
    print("Running tests...")
    print()
    
    print("=" * 60)
    test_attack_state_creation()
    print("=" * 60)
    
    print("=" * 60)
    test_base_planner_action_selection(Network(
        nodes=[
            Node(hostname="attacker-entry", ip_address="192.168.1.100", operating_system="Linux"),
            Node(hostname="web-server", ip_address="192.168.1.10", operating_system="Linux"),
            Node(hostname="database", ip_address="192.168.1.20", operating_system="Linux"),
            Node(hostname="ad-controller", ip_address="192.168.1.30", operating_system="Windows"),
        ],
        edges=[
            Edge(source="attacker-entry", destination="web-server"),
            Edge(source="web-server", destination="database"),
            Edge(source="web-server", destination="ad-controller"),
            Edge(source="database", destination="ad-controller"),
        ]
    ))
    print("=" * 60)
    
    print("=" * 60)
    test_adaptive_learning()
    print("=" * 60)
    
    print("=" * 60)
    test_attacker_profiles_valid()
    print("=" * 60)
    
    print()
    print("All tests PASSED!")
