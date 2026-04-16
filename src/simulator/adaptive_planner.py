"""
Адаптивный планировщик атак с элементами машинного обучения.

Расширяет базовый планировщик с учётом:
- Истории успешности предыдущих атак
- Вероятности обнаружения
- Обучения на основе результатов
- Баланса исследования и использования (exploration vs exploitation)
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import random
import math

from src.simulator.attack_state import AttackState, AttackAction, AttackAttempt
from src.simulator.stages import AttackStage, AttackStageGraph
from src.simulator.planner import AttackPlanner
from src.models.network import Network
from src.models.node import Node


class AdaptiveAttackPlanner(AttackPlanner):
    """
    Адаптивный планировщик атак с обучением.
    
    Расширяет базовый AttackPlanner механизмом обучения на основе
    результатов предыдущих попыток атак. Использует:
    - Q-learning подобное обновление оценок успешности
    - Exploration-exploitation баланс
    - Множественные факторы оценки действия
    
    Attributes:
        learning_rate: Коэффициент обучения (alpha) для обновления оценок
        exploration_rate: Вероятность случайного выбора (epsilon-greedy)
        learned_success_rates: Словарь оценок успешности техник/целей
    
    Example:
        >>> planner = AdaptiveAttackPlanner(profile)
        >>> action = planner.plan_next_action(state, network, context)
        >>> # После попытки...
        >>> planner.update_from_result(attempt)
    """
    
    # Веса для оценки действия
    SUCCESS_PROB_WEIGHT = 0.3
    TARGET_VALUE_WEIGHT = 0.25
    DETECTION_RISK_WEIGHT = 0.2
    HISTORICAL_WEIGHT = 0.15
    STEALTH_WEIGHT = 0.1
    
    def __init__(
        self,
        attacker_profile: Dict[str, Any],
        learning_rate: float = 0.3,
        exploration_rate: float = 0.1
    ) -> None:
        """
        Инициализация адаптивного планировщика.
        
        Args:
            attacker_profile: Профиль атакующего
            learning_rate: Коэффициент обучения [0.0, 1.0], по умолчанию 0.3
            exploration_rate: Вероятность исследования [0.0, 1.0], по умолчанию 0.1
        
        Raises:
            ValueError: Если learning_rate или exploration_rate вне диапазона [0, 1]
        """
        super().__init__(attacker_profile)
        
        if not 0.0 <= learning_rate <= 1.0:
            raise ValueError("learning_rate должен быть в диапазоне [0.0, 1.0]")
        if not 0.0 <= exploration_rate <= 1.0:
            raise ValueError("exploration_rate должен быть в диапазоне [0.0, 1.0]")
        
        self.learning_rate = learning_rate
        self.exploration_rate = exploration_rate
        
        # Инициализация словаря успешности техник
        self.learned_success_rates: Dict[str, float] = {}
        
        # История оценок для каждой стадии
        self.stage_history: Dict[str, List[Dict[str, float]]] = {}
    
    def plan_next_action(
        self,
        state: AttackState,
        network: Network,
        context: Dict[str, Any]
    ) -> AttackAction:
        """
        Планирование следующего действия с учётом истории.
        
        Расширяет базовый метод:
        1. Определяет candidates - возможные действия
        2. Оценивает каждое действие через _evaluate_action
        3. Добавляет элемент случайности (exploration)
        4. Выбирает лучшее действие
        
        Args:
            state: Текущее состояние атаки
            network: Модель сети
            context: Дополнительный контекст
        
        Returns:
            AttackAction: Следующее действие атаки
        """
        # Получение списка достижимых узлов
        reachable_nodes = self._find_reachable_nodes(state, network)
        
        # Fallback: если нет доступных узлов, пробуем атаковать
        # уже скомпрометированные узлы (для эскалации привилегий и т.д.)
        if not reachable_nodes:
            allow_compromised = context.get("allow_compromised_targets", False)
            if allow_compromised and state.compromised_nodes:
                reachable_nodes = state.compromised_nodes.copy()
            else:
                raise ValueError(
                    f"Нет достижимых узлов из узла '{state.current_node}' "
                    f"на стадии '{state.current_stage}'"
                )
        
        # Определение следующей стадии
        next_stage = self._get_next_stage(state)
        stage_value = next_stage.value if next_stage else state.current_stage
        
        # Оценка каждого возможного действия
        candidates: List[Dict[str, Any]] = []
        
        for node_id in reachable_nodes:
            node = network.get_node(node_id)
            if not node:
                continue
            
            # Базовая привлекательность
            attractiveness = self._calculate_attractiveness(node, network, context)
            
            # Историческая успешность для этой цели
            historical = self._get_historical_success(node_id, stage_value)
            
            # Оценка обнаружения
            detection_risk = self._estimate_detection_risk(node, stage_value, context)
            
            # Оценка скрытности
            stealth = self._estimate_stealth(node, state, context)
            
            # Вычисление комплексной оценки
            score = self._evaluate_action(
                success_prob=historical,
                target_value=attractiveness,
                detection_risk=detection_risk,
                historical=historical,
                stealth=stealth
            )
            
            candidates.append({
                "node_id": node_id,
                "score": score,
                "attractiveness": attractiveness,
                "historical": historical,
                "detection_risk": detection_risk,
                "stealth": stealth
            })
        
        # Exploration: случайный выбор с вероятностью exploration_rate
        if random.random() < self.exploration_rate and candidates:
            selected = random.choice(candidates)
        else:
            # Exploitation: выбор лучшего
            selected = max(candidates, key=lambda x: x["score"])
        
        # Выбор техники
        technique = self._select_technique(
            stage_value,
            selected["node_id"],
            self.attacker_profile
        )
        
        source_node = state.current_node or "attacker-entry"
        
        return AttackAction(
            stage=stage_value,
            technique=technique,
            source_node=source_node,
            target_node=selected["node_id"],
            expected_score=selected["score"],
            timestamp=datetime.now()
        )
    
    def update_from_result(self, attempt: AttackAttempt) -> None:
        """
        Обновление модели на основе результата попытки.
        
        Формула обновления: new_rate = old_rate * (1 - α) + result * α
        
        где:
        - α (alpha) = learning_rate
        - result = 1.0 для успешной, 0.0 для неуспешной атаки
        
        Args:
            attempt: Результат попытки атаки
        
        Note:
            Обнаруженные атаки также считаются неуспешными для модели
            (модель штрафуется за обнаружение)
        """
        # Определение результата: success без обнаружения = 1.0
        result = 1.0 if (attempt.success and not attempt.detected) else 0.0
        
        # Ключ для обучения: техника + целевой узел
        key = self._make_learning_key(attempt.action)
        
        # Получение текущей оценки
        old_rate = self.learned_success_rates.get(key, 0.5)  # Начальная оценка 0.5
        
        # Формула обновления: Q(s,a) = Q(s,a) + α * (r - Q(s,a))
        # new_rate = old_rate * (1 - α) + result * α
        new_rate = old_rate * (1 - self.learning_rate) + result * self.learning_rate
        
        # Обновление словаря
        self.learned_success_rates[key] = new_rate
        
        # Обновление истории стадии
        self._update_stage_history(
            attempt.action.stage,
            {
                "success": attempt.success,
                "detected": attempt.detected,
                "time_taken": attempt.time_taken,
                "score": new_rate
            }
        )
        
        # Адаптация exploration_rate на основе успешности
        self._adapt_exploration_rate()
    
    def _evaluate_action(
        self,
        success_prob: float,
        target_value: float,
        detection_risk: float,
        historical: float,
        stealth: float
    ) -> float:
        """
        Оценка действия на основе множественных факторов.
        
        Формула:
        Score = success_prob*0.3 + target_value*0.25 + (1-detection_risk)*0.2 
                + historical*0.15 + stealth*0.1
        
        Args:
            success_prob: Оценка вероятности успеха
            target_value: Ценность цели (привлекательность)
            detection_risk: Риск обнаружения [0.0, 1.0]
            historical: Историческая успешность
            stealth: Оценка скрытности [0.0, 1.0]
        
        Returns:
            float: Комплексная оценка действия [0.0, 1.0]
        """
        score = (
            success_prob * self.SUCCESS_PROB_WEIGHT +
            target_value * self.TARGET_VALUE_WEIGHT +
            (1 - detection_risk) * self.DETECTION_RISK_WEIGHT +
            historical * self.HISTORICAL_WEIGHT +
            stealth * self.STEALTH_WEIGHT
        )
        
        return min(max(score, 0.0), 1.0)  # Ограничение диапазоном
    
    def _get_historical_success(
        self,
        node_id: str,
        stage: str
    ) -> float:
        """
        Получение исторической успешности для узла/стадии.
        
        Args:
            node_id: Идентификатор узла
            stage: Стадия атаки
        
        Returns:
            float: Оценка успешности [0.0, 1.0]
        """
        # Поиск по ключу (техника + узел)
        for key, rate in self.learned_success_rates.items():
            if node_id in key:
                return rate
        
        # Fallback - средняя оценка
        return 0.5
    
    def _estimate_detection_risk(
        self,
        node: Node,
        stage: str,
        context: Dict[str, Any]
    ) -> float:
        """
        Оценка риска обнаружения для узла/стадии.
        
        Args:
            node: Узел-цель
            stage: Стадия атаки
            context: Контекст с дополнительной информацией
        
        Returns:
            float: Риск обнаружения [0.0, 1.0]
        """
        # Получение из контекста
        detection_model = context.get("detection_model")
        if detection_model:
            return detection_model.estimate_detection_risk(node, stage)
        
        # Базовая оценка на основе security_controls
        base_risk = 0.5
        
        if node.security_controls:
            # Наличие защитных механизмов снижает риск обнаружения
            control_factor = len(node.security_controls) * 0.1
            base_risk = max(0.1, base_risk - control_factor)
        
        # Уязвимости увеличивают риск
        if node.vulnerabilities:
            vuln_factor = len(node.vulnerabilities) * 0.05
            base_risk = min(0.9, base_risk + vuln_factor)
        
        # Стадия влияет на риск
        high_risk_stages = ["RECONNAISSANCE", "INITIAL_ACCESS", "IMPACT"]
        if stage in high_risk_stages:
            base_risk += 0.1
        
        return min(max(base_risk, 0.0), 1.0)
    
    def _estimate_stealth(
        self,
        node: Node,
        state: AttackState,
        context: Dict[str, Any]
    ) -> float:
        """
        Оценка скрытности атаки на узел.
        
        Args:
            node: Целевой узел
            state: Текущее состояние
            context: Контекст
        
        Returns:
            float: Оценка скрытности [0.0, 1.0]
        """
        # Базовое значение
        stealth = 0.5
        
        # Предыдущие атаки на этот узел снижают скрытность
        attempts_on_node = sum(
            1 for a in state.history 
            if a.action.target_node == node.hostname
        )
        
        if attempts_on_node > 0:
            stealth = max(0.1, stealth - attempts_on_node * 0.15)
        
        # Обнаруженные попытки значительно снижают скрытность
        detected_attempts = sum(
            1 for a in state.history 
            if a.action.target_node == node.hostname and a.detected
        )
        
        if detected_attempts > 0:
            stealth = max(0.1, stealth - detected_attempts * 0.3)
        
        return min(max(stealth, 0.0), 1.0)
    
    def _make_learning_key(self, action: AttackAction) -> str:
        """
        Создание ключа для обучения из действия.
        
        Args:
            action: Действие атаки
        
        Returns:
            str: Ключ для словаря оценок
        """
        return f"{action.technique}:{action.target_node}:{action.stage}"
    
    def _update_stage_history(
        self,
        stage: str,
        result: Dict[str, float]
    ) -> None:
        """
        Обновление истории стадии.
        
        Args:
            stage: Стадия атаки
            result: Результат попытки
        """
        if stage not in self.stage_history:
            self.stage_history[stage] = []
        
        # Ограничение размера истории (последние 100 записей)
        self.stage_history[stage].append(result)
        if len(self.stage_history[stage]) > 100:
            self.stage_history[stage].pop(0)
    
    def _adapt_exploration_rate(self) -> None:
        """
        Адаптация exploration_rate на основе общей успешности.
        
        При высокой успешности снижаем исследование,
        при низкой - увеличиваем.
        """
        if not self.learned_success_rates:
            return
        
        avg_success = sum(self.learned_success_rates.values()) / len(
            self.learned_success_rates
        )
        
        # Адаптация: при высокой успешности уменьшаем exploration
        if avg_success > 0.7:
            self.exploration_rate = max(0.05, self.exploration_rate * 0.9)
        # При низкой успешности увеличиваем exploration
        elif avg_success < 0.3:
            self.exploration_rate = min(0.3, self.exploration_rate * 1.1)
    
    def get_success_rate(self, technique: str, node: str) -> float:
        """
        Получение оценки успешности для конкретной техники/узла.
        
        Args:
            technique: Идентификатор техники
            node: Имя узла
        
        Returns:
            float: Оценка успешности или 0.5 если неизвестно
        """
        key = f"{technique}:{node}"
        return self.learned_success_rates.get(key, 0.5)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Получение статистики работы планировщика.
        
        Returns:
            Dict: Статистика включая среднюю успешность, exploration_rate и т.д.
        """
        stats = {
            "learning_rate": self.learning_rate,
            "exploration_rate": self.exploration_rate,
            "total_learned_keys": len(self.learned_success_rates),
        }
        
        if self.learned_success_rates:
            stats["average_success_rate"] = sum(
                self.learned_success_rates.values()
            ) / len(self.learned_success_rates)
            stats["min_success_rate"] = min(self.learned_success_rates.values())
            stats["max_success_rate"] = max(self.learned_success_rates.values())
        
        stats["stage_history_sizes"] = {
            stage: len(history) 
            for stage, history in self.stage_history.items()
        }
        
        return stats


# Пример использования
if __name__ == "__main__":
    from src.models.node import Node, Vulnerability
    from src.models.edge import Edge
    from src.models.network import Network
    
    # Создание тестовой сети
    nodes = [
        Node(hostname="web-server", ip_address="192.168.1.10", 
             operating_system="Linux", security_controls=["firewall", "ids"]),
        Node(hostname="db-server", ip_address="192.168.1.20",
             operating_system="Linux", 
             vulnerabilities=[Vulnerability(cve_id="CVE-2023-1234", cvss_score=9.8)]),
        Node(hostname="workstation", ip_address="192.168.1.30",
             operating_system="Windows", security_controls=["antivirus"])
    ]
    
    edges = [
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
    
    # Создание адаптивного планировщика
    planner = AdaptiveAttackPlanner(
        profile, 
        learning_rate=0.3,
        exploration_rate=0.1
    )
    
    # Начальное состояние
    state = AttackState()
    
    context = {
        "node_attributes": {
            "web-server": {"criticality": 0.7, "data_sensitivity": 0.6, "security_level": 0.4},
            "db-server": {"criticality": 0.9, "data_sensitivity": 0.9, "security_level": 0.3},
            "workstation": {"criticality": 0.4, "data_sensitivity": 0.5, "security_level": 0.6}
        }
    }
    
    print("=== Адаптивный планировщик атак ===")
    print(f"Начальный exploration_rate: {planner.exploration_rate}")
    
    # Симуляция нескольких попыток
    for i in range(5):
        action = planner.plan_next_action(state, network, context)
        
        # Симуляция результата
        success = random.random() > 0.4  # 60% успех
        detected = random.random() > 0.7 if success else False
        
        attempt = AttackAttempt(
            action=action,
            success=success,
            detected=detected,
            time_taken=random.uniform(0.5, 2.0)
        )
        
        # Обновление модели
        planner.update_from_result(attempt)
        
        print(f"\nПопытка {i+1}:")
        print(f"  Цель: {action.target_node}")
        print(f"  Техника: {action.technique}")
        print(f"  Успех: {success}, Обнаружен: {detected}")
        
        # Обновляем состояние если успешно
        if success:
            state.add_attempt(attempt)
    
    print(f"\nФинальный exploration_rate: {planner.exploration_rate}")
    print(f"\nСтатистика: {planner.get_statistics()}")
    print(f"\nИзученные оценки: {planner.learned_success_rates}")
