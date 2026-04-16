"""
Движок симуляции кибер-атак.

Моделирует процесс атаки на инфраструктуру с учётом:
- Профиля атакующего
- Структуры сети
- Моделей обнаружения и защиты
- Адаптивного планировщика атак
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any

from src.models.network import Network
from src.models.node import Node
from src.simulator.attack_state import AttackState, AttackAction, AttackAttempt
from src.simulator.adaptive_planner import AdaptiveAttackPlanner
from src.simulator.detection_model import MultiLayerDetectionModel
from src.simulator.exploitation_probability import ExploitationProbabilityCalculator
from src.simulator.stages import AttackStage

# Human factor imports (tasks 6.1-6.4)
try:
    from src.human_factor import (
        HumanBehaviorSimulator,
        PhishingModel,
        InsiderThreatModel,
        UserPersonality,
    )
    HUMAN_FACTOR_AVAILABLE = True
except ImportError:
    HUMAN_FACTOR_AVAILABLE = False


class DefenseModel:
    """
    Модель защиты узлов сети.
    
    Определяет вероятность успешного отражения атаки на основе:
    - Уровня защиты узла
    - Наличия security_controls
    - Типа атаки
    
    Attributes:
        base_defense_probability: Базовая вероятность защиты [0.0, 1.0]
        control_effectiveness: Эффективность каждого типа защитного механизма
    """
    
    def __init__(
        self,
        base_defense_probability: float = 0.3,
        control_effectiveness: Optional[Dict[str, float]] = None
    ) -> None:
        """
        Инициализация модели защиты.
        
        Args:
            base_defense_probability: Базовая вероятность отражения атаки
            control_effectiveness: Словарь эффективности защитных механизмов
        """
        if not 0.0 <= base_defense_probability <= 1.0:
            raise ValueError(
                "base_defense_probability должен быть в диапазоне [0.0, 1.0]"
            )
        
        self.base_defense_probability = base_defense_probability
        self.control_effectiveness = control_effectiveness or {
            "firewall": 0.3,
            "ids": 0.25,
            "antivirus": 0.2,
            "encryption": 0.15,
            "mfa": 0.35,
            "patching": 0.25,
            "segmentation": 0.3,
            "logging": 0.1,
            "backup": 0.05,
        }
    
    def calculate_defense_probability(
        self,
        node: Node,
        attack_stage: str,
        context: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        Расчёт вероятности успешной защиты от атаки.
        
        Args:
            node: Целевой узел
            attack_stage: Стадия атаки по MITRE ATT&CK
            context: Дополнительный контекст
            
        Returns:
            float: Вероятность успешной защиты [0.0, 1.0]
        """
        # Базовая вероятность
        defense_prob = self.base_defense_probability
        
        # Учёт защитных механизмов узла
        if node.security_controls:
            for control in node.security_controls:
                effectiveness = self.control_effectiveness.get(control.lower(), 0.1)
                defense_prob += effectiveness
        
        # Стадия атаки влияет на эффективность защиты
        high_impact_stages = ["IMPACT", "EXFILTRATION"]
        if attack_stage in high_impact_stages:
            defense_prob *= 1.2  # Повышенная защита на критических стадиях
        
        # Ограничение диапазоном [0.0, 1.0]
        return min(max(defense_prob, 0.0), 1.0)
    
    def apply_defense(
        self,
        node: Node,
        attack_successful: bool,
        attack_stage: str
    ) -> bool:
        """
        Применение защитных мер к атаке.
        
        Args:
            node: Целевой узел
            attack_successful: Флаг успешности атаки до защиты
            attack_stage: Стадия атаки
            
        Returns:
            True если атака отражена, False в противном случае
        """
        if not attack_successful:
            return True  # Атака уже неуспешна
        
        defense_prob = self.calculate_defense_probability(node, attack_stage)
        return random.random() < defense_prob


@dataclass
class SimulationResult:
    """
    Результат одной симуляции атаки.
    
    Attributes:
        run_id: Идентификатор запуска
        seed: Seed генератора случайных чисел
        success: Флаг успешности атаки (достижение IMPACT)
        time_to_compromise: Время до компрометации в секундах
        time_to_detect: Время до обнаружения в секундах (None если не обнаружена)
        attack_path: Список узлов в порядке атаки
        compromised_nodes: Список скомпрометированных узлов
        detected: Флаг обнаружения атаки
        full_history: Полная история попыток атак
    """
    run_id: int
    seed: int
    success: bool
    time_to_compromise: float
    time_to_detect: Optional[float]
    attack_path: List[str]
    compromised_nodes: List[str]
    detected: bool
    full_history: List[AttackAttempt] = field(default_factory=list)
    
    def __post_init__(self) -> None:
        """Валидация после инициализации."""
        if self.time_to_compromise < 0:
            raise ValueError("time_to_compromise не может быть отрицательным")
        if self.time_to_detect is not None and self.time_to_detect < 0:
            raise ValueError("time_to_detect не может быть отрицательным")


class SimulationEngine:
    """
    Движок симуляции кибер-атак.
    
    Координирует процесс симуляции атаки, включая:
    - Планирование действий атакующего
    - Расчёт вероятностей эксплуатации
    - Моделирование обнаружения (5 слоёв)
    - Применение защитных мер
    - Обновление состояния атаки
    
    Attributes:
        network: Модель целевой сети
        attacker_profile: Профиль атакующего
        planner: Адаптивный планировщик атак
        detection_model: Модель многослойного обнаружения
        defense_model: Модель защиты
    
    Example:
        >>> network = Network(nodes=[...], edges=[...])
        >>> profile = {"skill": "high", "resources": ["metasploit"]}
        >>> engine = SimulationEngine(network, profile, {})
        >>> result = engine.run_single_simulation(seed=42)
        >>> print(f"Success: {result.success}, Time: {result.time_to_compromise}")
    """
    
    # Максимальное количество шагов в симуляции
    MAX_STEPS: int = 50
    
    # Время выполнения одного шага (секунды)
    STEP_TIME: float = 1.0
    
    def __init__(
        self,
        network: Network,
        attacker_profile: Dict[str, Any],
        config: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Инициализация движка симуляции.
        
        Args:
            network: Модель сети
            attacker_profile: Профиль атакующего
            config: Дополнительная конфигурация
            
        Raises:
            ValueError: Если network некорректен или профиль неполный
        """
        if not network or not network.nodes:
            raise ValueError("network должен содержать хотя бы один узел")
        
        if "skill" not in attacker_profile:
            raise ValueError("В профиле атакующего обязателен параметр 'skill'")
        
        self.network = network
        self.attacker_profile = attacker_profile
        self.config = config or {}
        
        # Инициализация компонентов
        self.planner = AdaptiveAttackPlanner(
            attacker_profile=attacker_profile,
            learning_rate=self.config.get("learning_rate", 0.3),
            exploration_rate=self.config.get("exploration_rate", 0.1)
        )
        
        # Модель обнаружения
        detection_weights = self.config.get("detection_weights")
        self.detection_model = MultiLayerDetectionModel(detection_weights)
        
        # Модель защиты
        defense_config = self.config.get("defense", {})
        self.defense_model = DefenseModel(
            base_defense_probability=defense_config.get("base_probability", 0.3),
            control_effectiveness=defense_config.get("control_effectiveness")
        )
        
        # Калькулятор вероятности эксплуатации
        exploit_config = self.config.get("exploitation", {})
        self.exploitation_calculator = ExploitationProbabilityCalculator(
            alpha=exploit_config.get("alpha", 2.0),
            beta=exploit_config.get("beta", 2.0)
        )
        
        # Human factor components (tasks 6.1-6.4)
        self._human_factor_enabled = HUMAN_FACTOR_AVAILABLE and self.config.get("enable_human_factor", False)
        if self._human_factor_enabled:
            # Симулятор поведения человека
            self.human_behavior_simulator = HumanBehaviorSimulator()
            
            # Модель фишинга
            self.phishing_model = PhishingModel()
            
            # Модель инсайдерских угроз
            self.insider_threat_model = InsiderThreatModel()
            
            # Профиль пользователя по умолчанию
            self.default_personality = UserPersonality.create_balanced()
        
        # Счётчик запусков
        self._run_counter: int = 0
    
    def run_single_simulation(
        self,
        seed: int,
        node_security_config: Optional[Dict[str, Any]] = None,
    ) -> SimulationResult:
        """
        Запуск одной симуляции атаки.
        
        Args:
            seed: Seed для генератора случайных чисел
            node_security_config: Optional node security configuration from dashboard
            
        Returns:
            SimulationResult: Результат симуляции
        """
        self._run_counter += 1
        run_id = self._run_counter
        
        # Установка seed
        random.seed(seed)
        
        # Инициализация состояния атаки
        state = AttackState(
            current_stage=AttackStage.RECONNAISSANCE.value,
            current_node=None,
            compromised_nodes=[],
            history=[],
            start_time=datetime.now(),
            stage_entered_time={AttackStage.RECONNAISSANCE.value: datetime.now()}
        )
        
        # Начальный узел - первый в сети
        if self.network.nodes:
            initial_node = self.network.nodes[0].hostname
            state.current_node = initial_node
            state.compromised_nodes.append(initial_node)
        
        # Контекст для планировщика
        context = self._build_context(state, node_security_config)
        
        # Основной цикл симуляции
        step = 0
        detected_time: Optional[float] = None
        stuck_counter = 0  # Счётчик для обнаружения застревания
        
        while step < self.MAX_STEPS and not state.is_complete():
            # Выполнение одного шага атаки
            try:
                attempt = self._run_attack_step(state, context)
            except ValueError as e:
                # Если нет доступных узлов, пробуем альтернативную стратегию
                if "Нет достижимых узлов" in str(e):
                    stuck_counter += 1
                    if stuck_counter > 3:
                        # После 3 попыток - завершаем симуляцию
                        break
                    
                    # Пытаемся продолжить с текущего узла на той же стадии
                    context = self._build_fallback_context(state)
                    continue
                raise
            
            # Добавление попытки в историю
            state.add_attempt(attempt)
            
            # Проверка обнаружения
            if attempt.detected and detected_time is None:
                detected_time = attempt.timestamp.timestamp() - state.start_time.timestamp()
            
            # Обновление контекста после шага
            context = self._build_context(state)
            stuck_counter = 0  # Сброс счётчика при успешном шаге
            
            step += 1
        
        # Формирование результата
        time_to_compromise = state.get_total_duration()
        
        # Определение успешности атаки
        success = state.is_complete()
        
        # Определение обнаружения
        detected = detected_time is not None
        
        # Формирование пути атаки с дедупликацией последовательных узлов
        # (если один узел атакуется несколько раз подряд, он не дублируется в пути)
        attack_path = []
        last_node = None
        for a in state.history:
            target = a.action.target_node
            if target != last_node:
                attack_path.append(target)
                last_node = target
        
        return SimulationResult(
            run_id=run_id,
            seed=seed,
            success=success,
            time_to_compromise=time_to_compromise,
            time_to_detect=detected_time,
            attack_path=attack_path,
            compromised_nodes=state.compromised_nodes.copy(),
            detected=detected,
            full_history=state.history.copy()
        )
    
    def run_monte_carlo(
        self,
        n_runs: int,
        base_seed: int = 42,
        node_security_config: Optional[Dict[str, Any]] = None,
    ) -> List[SimulationResult]:
        """
        Запуск множественных симуляций (Monte Carlo).
        
        Args:
            n_runs: Количество запусков
            base_seed: Базовый seed для генерации последовательности seed'ов
            node_security_config: Optional node security configuration from dashboard
            
        Returns:
            List[SimulationResult]: Список результатов всех симуляций
        """
        start_time = time.time()
        
        results: List[SimulationResult] = []
        
        for i in range(n_runs):
            # Генерация уникального seed для каждого запуска
            seed = base_seed + i * 1337  # Простое смещение для разнообразия
            
            result = self.run_single_simulation(seed, node_security_config)
            results.append(result)
        
        elapsed = time.time() - start_time
        
        # Проверка требования: 100 запусков < 10 секунд
        if n_runs >= 100 and elapsed >= 10.0:
            import warnings
            warnings.warn(
                f"Monte Carlo с {n_runs} запусками занял {elapsed:.2f}с "
                f"(превышает рекомендуемые 10с)"
            )
        
        return results
    
    def _run_attack_step(
        self,
        state: AttackState,
        context: Dict[str, Any]
    ) -> AttackAttempt:
        """
        Выполнение одного шага атаки.
        
        Процесс включает:
        1. Планирование следующего действия
        2. Расчёт вероятности эксплуатации
        3. Расчёт обнаружения (5 слоёв)
        4. Monte Carlo сэмплирование исхода
        5. Применение защиты
        6. Обновление планировщика
        
        Args:
            state: Текущее состояние атаки
            context: Контекст для планирования
            
        Returns:
            AttackAttempt: Результат попытки атаки
        """
        # 1. Планирование следующего действия
        action = self.planner.plan_next_action(state, self.network, context)
        
        # 2. Расчёт вероятности эксплуатации
        exploitation_prob = self._calculate_exploitation_probability(
            action, context
        )
        
        # Human factor hooks (tasks 6.2, 6.3)
        human_factor_modifier = 1.0
        if self._human_factor_enabled:
            # Хук для фишинга на этапе initial_access
            if action.stage == AttackStage.INITIAL_ACCESS.value:
                human_factor_modifier = self._apply_phishing_hook(action, context)
            
            # Хук для инсайдера на этапе privilege_escalation
            if action.stage == AttackStage.PRIVILEGE_ESCALATION.value:
                human_factor_modifier = self._apply_insider_hook(action, context)
        
        # Apply human factor modifier to exploitation probability
        exploitation_prob = min(1.0, exploitation_prob * human_factor_modifier)
        
        # 3. Расчёт вероятности обнаружения (5 слоёв)
        detection_prob = self._calculate_detection_probability(
            action, context
        )
        
        # 4. Monte Carlo сэмплирование исхода
        exploit_success = random.random() < exploitation_prob
        detected = random.random() < detection_prob
        
        # 5. Применение защиты
        target_node = self.network.get_node(action.target_node)
        if target_node and exploit_success:
            defended = self.defense_model.apply_defense(
                target_node,
                exploit_success,
                action.stage
            )
            if defended:
                exploit_success = False
        
        # 6. Формирование результата
        outcome_details = {
            "exploitation_prob": exploitation_prob,
            "detection_prob": detection_prob,
            "defense_applied": target_node is not None
        }
        
        # Add human factor details if enabled
        if self._human_factor_enabled:
            outcome_details["human_factor_applied"] = True
            outcome_details["human_factor_modifier"] = human_factor_modifier
        
        attempt = AttackAttempt(
            action=action,
            success=exploit_success,
            detected=detected,
            time_taken=self.STEP_TIME,
            timestamp=datetime.now(),
            outcome_details=outcome_details
        )
        
        # 7. Обновление планировщика на основе результата
        self.planner.update_from_result(attempt)
        
        return attempt
    
    def _apply_phishing_hook(
        self,
        action,
        context: Dict[str, Any]
    ) -> float:
        """Apply phishing hook for initial_access stage (task 6.2).
        
        Args:
            action: Attack action
            context: Simulation context
            
        Returns:
            Modifier for exploitation probability
        """
        # Get current human state
        current_time = datetime.now()
        human_state = self.human_behavior_simulator.update_state(
            context=context.get("human_context", {}),
            current_time=current_time
        )
        
        # Get personality (from context or use default)
        personality = context.get("human_personality", self.default_personality)
        
        # Calculate click probability
        # Note: In a real simulation, we'd have actual phishing email data
        # For now, we use a moderate email as baseline
        from src.human_factor.phishing import PhishingEmail
        email = PhishingEmail(
            sophistication=0.5,
            sender_credibility=0.5,
            urgency=0.5,
            relevance=0.5
        )
        
        click_prob = self.phishing_model.calculate_click_probability(
            email, personality, human_state, context.get("human_context", {})
        )
        
        # Higher click probability = higher exploitation probability
        return 1.0 + click_prob
    
    def _apply_insider_hook(
        self,
        action,
        context: Dict[str, Any]
    ) -> float:
        """Apply insider threat hook for privilege_escalation stage (task 6.3).
        
        Args:
            action: Attack action
            context: Simulation context
            
        Returns:
            Modifier for exploitation probability
        """
        from src.human_factor.insider import InsiderProfile, MotivationType
        
        # Get or create insider profile
        insider_profile = context.get("insider_profile")
        if insider_profile is None:
            # Create a default insider profile for simulation
            insider_profile = InsiderProfile(
                motivation_type=MotivationType.FINANCIAL,
                financial_pressure=0.5,
                privileged=True
            )
        
        # Calculate attack probability
        attack_prob = self.insider_threat_model.calculate_attack_probability(
            insider_profile,
            context.get("insider_context", {})
        )
        
        # Higher attack probability = higher exploitation probability
        return 1.0 + attack_prob
    
    def _build_context(
        self,
        state: Optional[AttackState] = None,
        node_security_config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Построение контекста для планировщика.
        
        Args:
            state: Текущее состояние атаки (опционально)
            node_security_config: Node security configuration from dashboard
            
        Returns:
            Dict: Контекст для планирования
        """
        context: Dict[str, Any] = {
            "detection_model": self.detection_model,
            "defense_model": self.defense_model,
            "network": self.network,
            "attacker_profile": self.attacker_profile,
        }
        
        if node_security_config:
            context["node_security_config"] = node_security_config
        
        if state:
            context["current_stage"] = state.current_stage
            context["compromised_nodes"] = state.compromised_nodes
            context["history"] = state.history
        
        return context
    
    def _build_fallback_context(self, state: AttackState) -> Dict[str, Any]:
        """
        Построение fallback контекста при отсутствии доступных узлов.
        
        Позволяет планировщику продолжить атаку, даже если нет
        новых доступных узлов, путём разрешения атак на уже
        скомпрометированные узлы.
        
        Args:
            state: Текущее состояние атаки
            
        Returns:
            Dict: Модифицированный контекст
        """
        context = self._build_context(state)
        
        # Разрешаем атаки на уже скомпрометированные узлы
        context["allow_compromised_targets"] = True
        
        # Увеличиваем exploration rate для поиска альтернатив
        if hasattr(self.planner, 'exploration_rate'):
            self.planner.exploration_rate = min(0.5, self.planner.exploration_rate * 1.5)
        
        return context
    
    def _calculate_exploitation_probability(
        self,
        action: AttackAction,
        context: Dict[str, Any]
    ) -> float:
        """
        Расчёт вероятности успешной эксплуатации.
        
        Args:
            action: Планируемое действие
            context: Контекст, может содержать node_security_config для узла
            
        Returns:
            float: Вероятность эксплуатации [0.0, 1.0]
        """
        target_node = self.network.get_node(action.target_node)
        
        if not target_node:
            return 0.0
        
        node_security_config = context.get("node_security_config", {})
        target_config = node_security_config.get(action.target_node, {})
        
        cvss = 0.5
        
        if target_node.vulnerabilities:
            max_cvss = max(v.cvss_score for v in target_node.vulnerabilities)
            cvss = max_cvss / 10.0
        
        skill_map = {
            "novice": 0.3,
            "low": 0.3,
            "medium": 0.5,
            "high": 0.7,
            "expert": 0.85,
            "apt": 0.95,
            "insider": 0.90,
        }
        attacker_skill = skill_map.get(
            self.attacker_profile.get("skill", "medium"),
            0.5
        )
        
        patch_status_factor = 1.0
        if target_config:
            custom_patch_status = target_config.get("patch_status")
            if custom_patch_status == "patched":
                patch_status_factor = 0.05
            elif custom_patch_status == "partial":
                patch_status_factor = 0.5
            elif custom_patch_status == "not_patched":
                patch_status_factor = 1.0
        else:
            patch_status_factor = 1.0 if target_node.vulnerabilities else 0.3
        
        hardening = 1.0 - (len(target_node.security_controls) * 0.1)
        hardening = max(0.0, min(1.0, hardening))
        
        if target_config:
            exploitation_difficulty = target_config.get("exploitation_difficulty", 0.5)
            hardening = 1.0 - exploitation_difficulty
            hardening = max(0.0, min(1.0, hardening))
        
        exploit_availability = 0.7
        
        detection_prob = 0.5
        if target_config:
            detection_prob = target_config.get("detection_probability", 0.5)
            if not (0.0 <= detection_prob <= 1.0):
                detection_prob = 0.5
        
        security_effectiveness = 0.5
        if target_config:
            security_effectiveness = target_config.get("security_effectiveness", 0.5)
            if not (0.0 <= security_effectiveness <= 1.0):
                security_effectiveness = 0.5
        
        custom_context = 1.0 - security_effectiveness
        
        result = self.exploitation_calculator.calculate(
            cvss=cvss,
            exploit_availability=exploit_availability,
            attacker_skill=attacker_skill,
            patch_status=patch_status_factor,
            hardening=hardening,
            context=custom_context
        )
        
        return min(1.0, max(0.0, result))
    
    def _calculate_detection_probability(
        self,
        action: AttackAction,
        context: Dict[str, Any]
    ) -> float:
        """
        Расчёт вероятности обнаружения (5 слоёв).
        
        Использует MultiLayerDetectionModel для комбинирования
        вероятностей из 5 слоёв обнаружения.
        
        Args:
            action: Планируемое действие
            context: Контекст
            
        Returns:
            float: Общая вероятность обнаружения [0.0, 1.0]
        """
        target_node = self.network.get_node(action.target_node)
        
        if not target_node:
            return 0.0
        
        # Базовая вероятность обнаружения для каждого слоя
        # на основе стадии атаки и защитных механизмов
        base_detection = 0.15  # Сниженная базовая вероятность
        
        # Учёт security_controls - наличие снижает обнаружение атакующего
        if target_node.security_controls:
            control_factor = len(target_node.security_controls) * 0.03
            base_detection = max(0.05, base_detection - control_factor)
        
        # Учёт навыков атакующего - более опытные атакующие менее заметны
        skill = self.attacker_profile.get("skill", "medium")
        skill_reduction = {"low": 0.0, "medium": 0.05, "high": 0.1, "expert": 0.15}
        base_detection -= skill_reduction.get(skill, 0.0)
        
        # Стадия влияет на обнаружение
        high_risk_stages = [
            "RECONNAISSANCE", "INITIAL_ACCESS", "EXECUTION", "IMPACT"
        ]
        if action.stage in high_risk_stages:
            base_detection += 0.1
        
        # Предыдущие попытки на этом узле увеличивают риск обнаружения
        # (с меньшим коэффициентом для реалистичности)
        history = context.get("history", [])
        attempts_on_target = sum(
            1 for a in history
            if a.action.target_node == action.target_node
        )
        if attempts_on_target > 0:
            base_detection += attempts_on_target * 0.01  # Уменьшено с 0.05 до 0.01
        
        # Ограничение диапазоном
        base_detection = max(0.0, min(0.8, base_detection))
        
        # Генерация вероятностей для каждого слоя
        layer_probs: Dict[str, float] = {}
        
        # Слой 1: Signature-based (сигнатурный анализ)
        layer_probs["signature"] = base_detection * 1.2
        
        # Слой 2: Behavioral (поведенческий анализ)
        layer_probs["behavioral"] = base_detection * 0.9
        
        # Слой 3: Network (сетевой анализ)
        layer_probs["network"] = base_detection * 1.0
        
        # Слой 4: SIEM (корреляция событий)
        layer_probs["siem"] = base_detection * 0.8
        
        # Слой 5: Human (аналитики SOC)
        layer_probs["human"] = base_detection * 0.5
        
        # Комбинирование слоёв
        return self.detection_model.combine(layer_probs)
    
    def get_statistics(
        self,
        results: List[SimulationResult]
    ) -> Dict[str, Any]:
        """
        Получение статистики по результатам симуляций.
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Dict: Статистика
        """
        if not results:
            return {}
        
        total = len(results)
        successful = sum(1 for r in results if r.success)
        detected = sum(1 for r in results if r.detected)
        
        times = [r.time_to_compromise for r in results if r.success]
        detect_times = [r.time_to_detect for r in results if r.time_to_detect is not None]
        
        return {
            "total_runs": total,
            "success_rate": successful / total if total > 0 else 0.0,
            "detection_rate": detected / total if total > 0 else 0.0,
            "avg_time_to_compromise": sum(times) / len(times) if times else None,
            "avg_time_to_detect": sum(detect_times) / len(detect_times) if detect_times else None,
            "min_time_to_compromise": min(times) if times else None,
            "max_time_to_compromise": max(times) if times else None,
        }


# Пример использования
if __name__ == "__main__":
    from src.models.node import Node, Vulnerability
    from src.models.edge import Edge
    
    # Создание тестовой сети
    nodes = [
        Node(
            hostname="firewall",
            ip_address="192.168.1.1",
            operating_system="Linux",
            security_controls=["firewall", "ids"]
        ),
        Node(
            hostname="web-server",
            ip_address="192.168.1.10",
            operating_system="Linux",
            vulnerabilities=[Vulnerability(cve_id="CVE-2023-1234", cvss_score=9.8)],
            security_controls=["firewall"]
        ),
        Node(
            hostname="db-server",
            ip_address="192.168.1.20",
            operating_system="Linux",
            vulnerabilities=[Vulnerability(cve_id="CVE-2023-5678", cvss_score=8.5)]
        ),
        Node(
            hostname="workstation",
            ip_address="192.168.1.30",
            operating_system="Windows",
            security_controls=["antivirus"]
        )
    ]
    
    edges = [
        Edge(source="firewall", destination="web-server"),
        Edge(source="web-server", destination="db-server"),
        Edge(source="web-server", destination="workstation"),
        Edge(source="db-server", destination="workstation")
    ]
    
    network = Network(nodes=nodes, edges=edges)
    
    # Профиль атакующего
    profile = {
        "skill": "high",
        "resources": ["metasploit", "nmap", "Responder"],
        "target_preferences": ["db-server", "workstation"]
    }
    
    # Конфигурация
    config = {
        "learning_rate": 0.3,
        "exploration_rate": 0.1,
        "detection_weights": {
            "signature": 0.2,
            "behavioral": 0.2,
            "network": 0.2,
            "siem": 0.2,
            "human": 0.2
        },
        "defense": {
            "base_probability": 0.3
        }
    }
    
    # Создание движка
    engine = SimulationEngine(network, profile, config)
    
    # Запуск одной симуляции
    print("=== Запуск одной симуляции ===")
    result = engine.run_single_simulation(seed=42)
    print(f"Успех: {result.success}")
    print(f"Время до компрометации: {result.time_to_compromise:.2f} сек")
    print(f"Обнаружена: {result.detected}")
    print(f"Время до обнаружения: {result.time_to_detect}")
    print(f"Скомпрометированные узлы: {result.compromised_nodes}")
    print(f"Путь атаки: {result.attack_path}")
    print()
    
    # Запуск Monte Carlo
    print("=== Запуск Monte Carlo (100 запусков) ===")
    start = time.time()
    results = engine.run_monte_carlo(n_runs=100, base_seed=42)
    elapsed = time.time() - start
    
    stats = engine.get_statistics(results)
    print(f"Время выполнения: {elapsed:.2f} сек")
    print(f"Успешных атак: {stats['success_rate']*100:.1f}%")
    print(f"Обнаруженных атак: {stats['detection_rate']*100:.1f}%")
    if stats['avg_time_to_compromise']:
        print(f"Среднее время до компрометации: {stats['avg_time_to_compromise']:.2f} сек")
    if stats['avg_time_to_detect']:
        print(f"Среднее время до обнаружения: {stats['avg_time_to_detect']:.2f} сек")
