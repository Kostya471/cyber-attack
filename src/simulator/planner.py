"""
Базовый планировщик атак для симулятора киберугроз.

Определяет логику выбора следующего действия атаки на основе:
- Профиля атакующего
- Текущего состояния атаки
- Структуры сети
- Доступных целей
"""

from typing import Dict, List, Optional, Any
from datetime import datetime

from src.simulator.attack_state import AttackState, AttackAction
from src.simulator.stages import AttackStage, AttackStageGraph
from src.models.network import Network
from src.models.node import Node


# Типы узлов для расширенной информации
class NodeAttributes:
    """Расширенные атрибуты узла для оценки привлекательности."""
    
    def __init__(
        self,
        hostname: str,
        criticality: float = 0.5,
        data_sensitivity: float = 0.5,
        security_level: float = 0.5,
        network_position: str = "internal"
    ):
        self.hostname = hostname
        self.criticality = criticality  # 0.0 - 1.0 (важность узла)
        self.data_sensitivity = data_sensitivity  # 0.0 - 1.0 (чувствительность данных)
        self.security_level = security_level  # 0.0 - 1.0 (уровень защиты)
        self.network_position = network_position  # external, perimeter, internal


class AttackPlanner:
    """
    Базовый планировщик атак.
    
    Реализует стратегию выбора целей и техник атаки на основе
    оценки привлекательности узлов и текущего состояния атаки.
    
    Attributes:
        attacker_profile: Профиль атакующего (навыки, ресурсы, предпочтения)
        stage_graph: Граф стадий атаки MITRE ATT&CK
    
    Example:
        >>> profile = {"skill": "high", "resources": ["metasploit"], "target_preferences": ["db-server"]}
        >>> planner = AttackPlanner(profile)
        >>> action = planner.plan_next_action(state, network, {})
    """
    
    # Веса для расчёта привлекательности
    CRITICALITY_WEIGHT = 0.4
    DATA_SENSITIVITY_WEIGHT = 0.3
    SECURITY_LEVEL_WEIGHT = 0.3
    
    # Техники по умолчанию для каждой стадии
    DEFAULT_TECHNIQUES: Dict[str, List[str]] = {
        "RECONNAISSANCE": ["T1595", "T1592", "T1589"],
        "RESOURCE_DEVELOPMENT": ["T1583", "T1584", "T1587"],
        "INITIAL_ACCESS": ["T1566", "T1190", "T1133"],
        "EXECUTION": ["T1059", "T1204", "T1203"],
        "PERSISTENCE": ["T1547", "T1053", "T1136"],
        "PRIVILEGE_ESCALATION": ["T1068", "T1548", "T1134"],
        "DEFENSE_EVASION": ["T1070", "T1036", "T1027"],
        "CREDENTIAL_ACCESS": ["T1110", "T1555", "T1003"],
        "DISCOVERY": ["T1087", "T1082", "T1083"],
        "LATERAL_MOVEMENT": ["T1021", "T1080", "T1570"],
        "COLLECTION": ["T1560", "T1119", "T1005"],
        "COMMAND_AND_CONTROL": ["T1071", "T1573", "T1105"],
        "EXFILTRATION": ["T1041", "T1048", "T1567"],
        "IMPACT": ["T1486", "T1489", "T1490"]
    }
    
    def __init__(self, attacker_profile: Dict[str, Any]) -> None:
        """
        Инициализация планировщика атак.
        
        Args:
            attacker_profile: Словарь с профилем атакующего:
                - skill: уровень навыков (low/medium/high)
                - resources: доступные ресурсы/инструменты
                - target_preferences: предпочтительные цели
        
        Raises:
            ValueError: Если профиль некорректен
        """
        self.attacker_profile = attacker_profile
        self.stage_graph = AttackStageGraph()
        
        # Валидация профиля
        if "skill" not in attacker_profile:
            raise ValueError("В профиле атакующего обязателен параметр 'skill'")
    
    def plan_next_action(
        self,
        state: AttackState,
        network: Network,
        context: Dict[str, Any]
    ) -> AttackAction:
        """
        Планирование следующего действия атаки.
        
        Основной метод планировщика, который:
        1. Находит достижимые узлы из текущей позиции
        2. Оценивает привлекательность каждого узла
        3. Выбирает наиболее привлекательную цель
        4. Выбирает технику атаки для выбранной стадии
        
        Args:
            state: Текущее состояние атаки
            network: Модель сети
            context: Дополнительный контекст (расширенные атрибуты узлов и т.д.)
        
        Returns:
            AttackAction: Следующее действие атаки
        
        Raises:
            ValueError: Если нет доступных целей
        """
        # Получение списка достижимых узлов
        reachable_nodes = self._find_reachable_nodes(state, network)
        
        if not reachable_nodes:
            raise ValueError(
                f"Нет достижимых узлов из узла '{state.current_node}' "
                f"на стадии '{state.current_stage}'"
            )
        
        # Оценка привлекательности каждого узла
        attractiveness_scores = {}
        for node_id in reachable_nodes:
            node = network.get_node(node_id)
            if node:
                attractiveness_scores[node_id] = self._calculate_attractiveness(
                    node, network, context
                )
        
        # Выбор наиболее привлекательного узла
        target_node = max(
            attractiveness_scores,
            key=attractiveness_scores.get
        )
        
        # Определение следующей стадии
        next_stage = self._get_next_stage(state)
        
        # Выбор техники атаки
        technique = self._select_technique(
            next_stage.value if next_stage else state.current_stage,
            target_node,
            self.attacker_profile
        )
        
        # Определение источника атаки
        source_node = state.current_node or "attacker-entry"
        
        return AttackAction(
            stage=next_stage.value if next_stage else state.current_stage,
            technique=technique,
            source_node=source_node,
            target_node=target_node,
            expected_score=attractiveness_scores.get(target_node, 0.5),
            timestamp=datetime.now()
        )
    
    def _find_reachable_nodes(
        self,
        state: AttackState,
        network: Network
    ) -> List[str]:
        """
        Поиск достижимых узлов из текущей позиции.
        
        На первой стадии (RECONNAISSANCE) возвращает все узлы сети.
        На последующих стадиях - узлы, доступные через скомпрометированные
        узлы согласно связям в графе сети.
        
        Args:
            state: Текущее состояние атаки
            network: Модель сети
        
        Returns:
            List[str]: Список идентификаторов достижимых узлов
        """
        # На начальной стадии - все узлы сети
        if state.current_stage == "RECONNAISSANCE":
            return [node.hostname for node in network.nodes]
        
        # Если есть скомпрометированные узлы - ищем связанные
        if state.compromised_nodes:
            reachable = set()
            
            # Добавляем все узлы, связанные с скомпрометированными
            for edge in network.edges:
                if edge.source in state.compromised_nodes:
                    reachable.add(edge.destination)
                if edge.destination in state.compromised_nodes:
                    reachable.add(edge.source)
            
            # Также добавляем сами скомпрометированные узлы
            # (для действий на том же узле)
            reachable.update(state.compromised_nodes)
            
            # Фильтруем: исключаем уже скомпрометированные для атак,
            # но оставляем для reconnaissance/discovery
            if state.current_stage in ["DISCOVERY", "RECONNAISSANCE"]:
                return list(reachable)
            
            # Для остальных стадий - только нескомпрометированные
            return [n for n in reachable if n not in state.compromised_nodes]
        
        # Fallback - все узлы
        return [node.hostname for node in network.nodes]
    
    def _calculate_attractiveness(
        self,
        target: Node,
        network: Network,
        context: Dict[str, Any]
    ) -> float:
        """
        Расчёт привлекательности цели.
        
        Формула: criticality*0.4 + data_sensitivity*0.3 + (1-security_level)*0.3
        
        Args:
            target: Целевой узел
            network: Модель сети (для получения связей)
            context: Контекст с дополнительными атрибутами узлов
        
        Returns:
            float: Оценка привлекательности в диапазоне [0.0, 1.0]
        """
        # Получение расширенных атрибутов из контекста
        node_attrs = context.get("node_attributes", {})
        
        # Получаем атрибуты узла из контекста или используем значения по умолчанию
        if target.hostname in node_attrs:
            attrs = node_attrs[target.hostname]
            criticality = attrs.get("criticality", 0.5)
            data_sensitivity = attrs.get("data_sensitivity", 0.5)
            security_level = attrs.get("security_level", 0.5)
        else:
            # Значения по умолчанию
            criticality = 0.5
            data_sensitivity = 0.5
            security_level = 0.5
        
        # Применение формулы
        attractiveness = (
            criticality * self.CRITICALITY_WEIGHT +
            data_sensitivity * self.DATA_SENSITIVITY_WEIGHT +
            (1 - security_level) * self.SECURITY_LEVEL_WEIGHT
        )
        
        # Бонус за предпочтения атакующего
        if "target_preferences" in self.attacker_profile:
            if target.hostname in self.attacker_profile["target_preferences"]:
                attractiveness *= 1.2  # 20% бонус
        
        return min(attractiveness, 1.0)  # Ограничение максимумом
    
    def _select_technique(
        self,
        stage: str,
        target: str,
        attacker: Dict[str, Any]
    ) -> str:
        """
        Выбор техники атаки для заданной стадии.
        
        Args:
            stage: Стадия атаки по MITRE ATT&CK
            target: Имя целевого узла
            attacker: Профиль атакующего
        
        Returns:
            str: Идентификатор техники MITRE (например, T1566)
        """
        # Получение списка техник для стадии
        techniques = self.DEFAULT_TECHNIQUES.get(stage, ["T1000"])
        
        if not techniques:
            return "T1000"  # Generic technique fallback
        
        # Простая логика выбора на основе уровня навыков
        skill = attacker.get("skill", "medium").lower()
        
        if skill == "low" and techniques:
            # Низкий уровень - базовые техники
            return techniques[0] if len(techniques) > 0 else "T1000"
        elif skill == "high" and len(techniques) > 1:
            # Высокий уровень - продвинутые техники
            return techniques[-1]
        
        # По умолчанию - средняя техника
        mid_index = len(techniques) // 2
        return techniques[mid_index] if techniques else "T1000"
    
    def _get_next_stage(self, state: AttackState) -> Optional[AttackStage]:
        """
        Определение следующей стадии атаки.
        
        Args:
            state: Текущее состояние атаки
        
        Returns:
            Optional[AttackStage]: Следующая стадия или None
        """
        current = AttackStage(state.current_stage)
        next_stages = self.stage_graph.get_next_stages(current)
        
        if next_stages:
            return next_stages[0]  # Возвращаем первую доступную стадию
        
        return None


# Пример использования
if __name__ == "__main__":
    from src.models.node import Node, Vulnerability
    
    # Создание тестовой сети
    nodes = [
        Node(hostname="web-server", ip_address="192.168.1.10", 
             operating_system="Linux", security_controls=["firewall"]),
        Node(hostname="db-server", ip_address="192.168.1.20",
             operating_system="Linux", vulnerabilities=[Vulnerability(cve_id="CVE-2023-1234", cvss_score=9.8)]),
        Node(hostname="workstation", ip_address="192.168.1.30",
             operating_system="Windows")
    ]
    
    from src.models.edge import Edge
    edges = [
        Edge(source="web-server", destination="db-server"),
        Edge(source="web-server", destination="workstation")
    ]
    
    from src.models.network import Network
    network = Network(nodes=nodes, edges=edges)
    
    # Профиль атакующего
    profile = {
        "skill": "high",
        "resources": ["metasploit", "nmap"],
        "target_preferences": ["db-server"]
    }
    
    # Создание планировщика
    planner = AttackPlanner(profile)
    
    # Создание состояния атаки
    state = AttackState()
    
    # Контекст с атрибутами узлов
    context = {
        "node_attributes": {
            "web-server": {"criticality": 0.7, "data_sensitivity": 0.6, "security_level": 0.4},
            "db-server": {"criticality": 0.9, "data_sensitivity": 0.9, "security_level": 0.3},
            "workstation": {"criticality": 0.4, "data_sensitivity": 0.5, "security_level": 0.6}
        }
    }
    
    # Планирование действия
    action = planner.plan_next_action(state, network, context)
    
    print("=== Базовый планировщик атак ===")
    print(f"Стадия: {action.stage}")
    print(f"Техника: {action.technique}")
    print(f"Источник: {action.source_node}")
    print(f"Цель: {action.target_node}")
    print(f"Ожидаемая оценка: {action.expected_score:.2f}")
