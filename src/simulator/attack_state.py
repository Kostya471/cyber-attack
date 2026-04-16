"""
Классы состояний атаки для симулятора киберугроз.

Моделирует текущее состояние атаки в рамках MITRE ATT&CK:
- AttackState: текущее состояние атаки
- AttackAction: действие атаки
- AttackAttempt: результат попытки атаки
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict
from src.simulator.stages import AttackStage, AttackStageGraph

# Время выполнения одного шага (секунды)
STEP_TIME = 1.0


@dataclass
class AttackAction:
    """
    Действие атаки - представляет отдельный шаг в цепочке атаки.
    
    Attributes:
        stage: Стадия атаки по MITRE ATT&CK
        technique: Идентификатор техники MITRE (например, T1566)
        source_node: Узел-источник атаки
        target_node: Целевой узел атаки
        expected_score: Ожидаемая оценка привлекательности узла
        timestamp: Время выполнения действия
    """
    stage: str
    technique: str
    source_node: str
    target_node: str
    expected_score: float
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Валидация после инициализации"""
        if not self.stage:
            raise ValueError("stage не может быть пустым")
        if not self.technique:
            raise ValueError("technique не может быть пустым")
        if not self.source_node:
            raise ValueError("source_node не может быть пустым")
        if not self.target_node:
            raise ValueError("target_node не может быть пустым")
        if self.expected_score < 0 or self.expected_score > 1:
            raise ValueError("expected_score должен быть в диапазоне [0, 1]")


@dataclass
class AttackAttempt:
    """
    Попытка атаки - результат выполнения действия.
    
    Attributes:
        action: Предпринятое действие атаки
        success: Флаг успешности атаки
        detected: Флаг обнаружения атаки
        time_taken: Время выполнения в секундах
        timestamp: Время попытки
        outcome_details: Дополнительные детали исхода
    """
    action: AttackAction
    success: bool
    detected: bool
    time_taken: float
    timestamp: datetime = field(default_factory=datetime.now)
    outcome_details: Optional[Dict] = None
    
    def __post_init__(self):
        """Валидация после инициализации"""
        if self.time_taken < 0:
            raise ValueError("time_taken не может быть отрицательным")
        if self.outcome_details is None:
            self.outcome_details = {}


@dataclass
class AttackState:
    """
    Состояние атаки - представляет текущее состояние симуляции атаки.
    
    Отслеживает:
    - Текущую стадию атаки по MITRE ATT&CK
    - Текущий скомпрометированный узел
    - Все скомпрометированные узлы
    - Историю попыток атак
    - Время входа в каждую стадию
    
    Attributes:
        current_stage: Текущая стадия MITRE ATT&CK
        current_node: Текущий скомпрометированный узел
        compromised_nodes: Список всех скомпрометированных узлов
        history: История попыток атак
        start_time: Время начала атаки
        stage_entered_time: Словарь времени входа в каждую стадию
    """
    current_stage: str = "RECONNAISSANCE"
    current_node: Optional[str] = None
    compromised_nodes: List[str] = field(default_factory=list)
    history: List[AttackAttempt] = field(default_factory=list)
    start_time: datetime = field(default_factory=datetime.now)
    stage_entered_time: Dict[str, datetime] = field(default_factory=dict)
    
    def __post_init__(self):
        """Инициализация после создания"""
        # Инициализация времени входа в начальную стадию
        if self.current_stage and self.current_stage not in self.stage_entered_time:
            self.stage_entered_time[self.current_stage] = datetime.now()
    
    def add_attempt(self, attempt: AttackAttempt) -> None:
        """
        Добавить попытку в историю атак.
        
        Args:
            attempt: Попытка атаки для добавления в историю
        """
        if not isinstance(attempt, AttackAttempt):
            raise TypeError("attempt должен быть экземпляром AttackAttempt")
        
        self.history.append(attempt)
        
        # Обновление состояния при успешной атаке
        if attempt.success:
            # Добавление целевого узла в скомпрометированные
            if attempt.action.target_node not in self.compromised_nodes:
                self.compromised_nodes.append(attempt.action.target_node)
            
            # Обновление текущего узла
            self.current_node = attempt.action.target_node
            
            # Переход на новую стадию
            new_stage = attempt.action.stage
            if new_stage != self.current_stage:
                self._transition_to_stage(new_stage)
    
    def _transition_to_stage(self, new_stage: str) -> None:
        """
        Переход на новую стадию атаки.
        
        Args:
            new_stage: Новая стадия атаки
        """
        if new_stage not in self.stage_entered_time:
            self.stage_entered_time[new_stage] = datetime.now()
        self.current_stage = new_stage
    
    def get_stage_duration(self, stage: str) -> float:
        """
        Получить длительность нахождения в указанной стадии.
        
        Args:
            stage: Название стадии для расчета длительности
            
        Returns:
            Длительность в секундах, или 0 если стадия не была посещена
        """
        if stage not in self.stage_entered_time:
            return 0.0
        
        # Если это текущая стадия, вычисляем от времени входа до сейчас
        if stage == self.current_stage:
            entered_time = self.stage_entered_time[stage]
            return (datetime.now() - entered_time).total_seconds()
        
        # Для завершенных стадий вычисляем по последней записи истории
        stage_attempts = [
            a for a in self.history 
            if a.action.stage == stage
        ]
        
        if not stage_attempts:
            return 0.0
        
        # Время последней попытки на этой стадии
        last_attempt = stage_attempts[-1]
        entered_time = self.stage_entered_time.get(stage)
        
        if entered_time is None:
            return 0.0
        
        return (last_attempt.timestamp - entered_time).total_seconds()
    
    def is_complete(self) -> bool:
        """
        Проверить достигнута ли финальная стадия (IMPACT).
        
        Returns:
            True если атака достигла стадии IMPACT
        """
        return self.current_stage == AttackStage.IMPACT.value
    
    def get_total_duration(self) -> float:
        """
        Получить общую длительность атаки.
        
        Returns:
            Общая длительность в секундах (симулированное время)
        """
        return len(self.history) * STEP_TIME
    
    def get_compromised_count(self) -> int:
        """
        Получить количество скомпрометированных узлов.
        
        Returns:
            Количество узлов
        """
        return len(self.compromised_nodes)
    
    def get_successful_attempts(self) -> List[AttackAttempt]:
        """
        Получить список успешных попыток атак.
        
        Returns:
            Список успешных попыток
        """
        return [a for a in self.history if a.success]
    
    def get_detected_attempts(self) -> List[AttackAttempt]:
        """
        Получить список обнаруженных попыток атак.
        
        Returns:
            Список обнаруженных попыток
        """
        return [a for a in self.history if a.detected]
    
    def get_stage_history(self, stage: str) -> List[AttackAttempt]:
        """
        Получить историю попыток для указанной стадии.
        
        Args:
            stage: Название стадии
            
        Returns:
            Список попыток для указанной стадии
        """
        return [a for a in self.history if a.action.stage == stage]
    
    def get_available_next_stages(self) -> List[str]:
        """
        Получить доступные следующие стадии на основе текущей.
        
        Returns:
            Список доступных стадий
        """
        graph = AttackStageGraph()
        current = AttackStage(self.current_stage)
        next_stages = graph.get_next_stages(current)
        return [s.value for s in next_stages]
    
    def can_transition_to(self, target_stage: str) -> bool:
        """
        Проверить возможность перехода на целевую стадию.
        
        Args:
            target_stage: Целевая стадия
            
        Returns:
            True если переход возможен
        """
        available = self.get_available_next_stages()
        return target_stage in available
    
    def __repr__(self) -> str:
        return (
            f"AttackState(stage={self.current_stage}, "
            f"node={self.current_node}, "
            f"compromised={len(self.compromised_nodes)}, "
            f"attempts={len(self.history)})"
        )


# Пример использования
if __name__ == "__main__":
    from datetime import timedelta
    
    # Создание графа стадий
    graph = AttackStageGraph()
    print("=== Доступные стадии из графа ===")
    print(f"Всего стадий: {len(graph.stages)}")
    
    # Создание состояния атаки
    state = AttackState()
    print(f"\n=== Начальное состояние ===")
    print(f"Стадия: {state.current_stage}")
    print(f"Узел: {state.current_node}")
    print(f"Скомпрометировано: {state.compromised_nodes}")
    
    # Создание действия атаки
    action = AttackAction(
        stage="INITIAL_ACCESS",
        technique="T1566",
        source_node="attacker-server",
        target_node="web-server-01",
        expected_score=0.8
    )
    
    # Создание попытки атаки
    attempt = AttackAttempt(
        action=action,
        success=True,
        detected=False,
        time_taken=1.5,
        outcome_details={"method": "phishing", "credentials_obtained": True}
    )
    
    # Добавление попытки в историю
    state.add_attempt(attempt)
    
    print(f"\n=== После успешной атаки ===")
    print(f"Стадия: {state.current_stage}")
    print(f"Текущий узел: {state.current_node}")
    print(f"Скомпрометировано: {state.compromised_nodes}")
    print(f"Доступные следующие стадии: {state.get_available_next_stages()}")
    
    # Добавление еще одной попытки
    action2 = AttackAction(
        stage="EXECUTION",
        technique="T1059",
        source_node="web-server-01",
        target_node="web-server-01",
        expected_score=0.9
    )
    attempt2 = AttackAttempt(
        action=action2,
        success=True,
        detected=False,
        time_taken=0.8
    )
    state.add_attempt(attempt2)
    
    print(f"\n=== После перехода на EXECUTION ===")
    print(f"Стадия: {state.current_stage}")
    print(f"Длительность стадии EXECUTION: {state.get_stage_duration('EXECUTION'):.2f} сек")
    print(f"Общая длительность: {state.get_total_duration():.2f} сек")
    print(f"Всего попыток: {len(state.history)}")
    print(f"Успешных: {len(state.get_successful_attempts())}")
    print(f"Обнаруженных: {len(state.get_detected_attempts())}")
