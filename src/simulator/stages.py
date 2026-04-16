"""
Attack Stage Graph - моделирование цепочки атак по MITRE ATT&CK
"""
import enum
import json
from typing import List, Dict, Optional


class AttackStage(enum.Enum):
    """14 стадий MITRE ATT&CK матрицы"""
    RECONNAISSANCE = "RECONNAISSANCE"
    RESOURCE_DEVELOPMENT = "RESOURCE_DEVELOPMENT"
    INITIAL_ACCESS = "INITIAL_ACCESS"
    EXECUTION = "EXECUTION"
    PERSISTENCE = "PERSISTENCE"
    PRIVILEGE_ESCALATION = "PRIVILEGE_ESCALATION"
    DEFENSE_EVASION = "DEFENSE_EVASION"
    CREDENTIAL_ACCESS = "CREDENTIAL_ACCESS"
    DISCOVERY = "DISCOVERY"
    LATERAL_MOVEMENT = "LATERAL_MOVEMENT"
    COLLECTION = "COLLECTION"
    COMMAND_AND_CONTROL = "COMMAND_AND_CONTROL"
    EXFILTRATION = "EXFILTRATION"
    IMPACT = "IMPACT"


class AttackStageGraph:
    """
    Граф стадий атаки с матрицей допустимых переходов.
    
    Реализует 14 стадий MITRE ATT&CK Enterprise:
    - RECONNAISSANCE (разведка)
    - RESOURCE_DEVELOPMENT (разработка ресурсов)
    - INITIAL_ACCESS (начальный доступ)
    - EXECUTION (выполнение)
    - PERSISTENCE (персистентность)
    - PRIVILEGE_ESCALATION (повышение привилегий)
    - DEFENSE_EVASION (обход защиты)
    - CREDENTIAL_ACCESS (доступ к учетным данным)
    - DISCOVERY (разведка)
    - LATERAL_MOVEMENT (боковое перемещение)
    - COLLECTION (сбор данных)
    - COMMAND_AND_CONTROL (управление)
    - EXFILTRATION (эксфильтрация)
    - IMPACT (воздействие)
    """
    
    def __init__(self, mitre_data_path: str = 'src/data/mitre_attack.json'):
        self.stages = list(AttackStage)
        self.mitre_data_path = mitre_data_path
        self._mitre_data: Optional[Dict] = None
        self.transitions = self._build_transitions()
    
    def _load_mitre_data(self) -> Dict:
        """Загрузка данных MITRE ATT&CK"""
        if self._mitre_data is None:
            try:
                with open(self.mitre_data_path, 'r') as f:
                    self._mitre_data = json.load(f)
            except FileNotFoundError:
                self._mitre_data = {}
        return self._mitre_data
    
    def _build_transitions(self) -> Dict[AttackStage, List[AttackStage]]:
        """
        Построение матрицы допустимых переходов между стадиями.
        
        Граф переходов моделирует типичные цепочки атак:
        - RECONNAISSANCE -> RESOURCE_DEVELOPMENT, INITIAL_ACCESS
        - RESOURCE_DEVELOPMENT -> INITIAL_ACCESS
        - INITIAL_ACCESS -> EXECUTION
        - EXECUTION -> PERSISTENCE (прямой переход)
        - EXECUTION -> DEFENSE_EVASION (альтернативный)
        - PERSISTENCE -> PRIVILEGE_ESCALATION
        - PRIVILEGE_ESCALATION -> DEFENSE_EVASION, CREDENTIAL_ACCESS, DISCOVERY
        - DEFENSE_EVASION -> CREDENTIAL_ACCESS, DISCOVERY
        - CREDENTIAL_ACCESS -> DISCOVERY
        - DISCOVERY -> LATERAL_MOVEMENT
        - LATERAL_MOVEMENT -> COLLECTION
        - COLLECTION -> COMMAND_AND_CONTROL
        - COMMAND_AND_CONTROL -> EXFILTRATION
        - EXFILTRATION -> IMPACT
        """
        transitions = {
            AttackStage.RECONNAISSANCE: [
                AttackStage.RESOURCE_DEVELOPMENT,
                AttackStage.INITIAL_ACCESS
            ],
            AttackStage.RESOURCE_DEVELOPMENT: [
                AttackStage.INITIAL_ACCESS
            ],
            AttackStage.INITIAL_ACCESS: [
                AttackStage.EXECUTION
            ],
            AttackStage.EXECUTION: [
                AttackStage.PERSISTENCE,
                AttackStage.DEFENSE_EVASION,
                AttackStage.CREDENTIAL_ACCESS
            ],
            AttackStage.PERSISTENCE: [
                AttackStage.PRIVILEGE_ESCALATION,
                AttackStage.DEFENSE_EVASION
            ],
            AttackStage.PRIVILEGE_ESCALATION: [
                AttackStage.DEFENSE_EVASION,
                AttackStage.CREDENTIAL_ACCESS,
                AttackStage.DISCOVERY
            ],
            AttackStage.DEFENSE_EVASION: [
                AttackStage.CREDENTIAL_ACCESS,
                AttackStage.DISCOVERY,
                AttackStage.PRIVILEGE_ESCALATION
            ],
            AttackStage.CREDENTIAL_ACCESS: [
                AttackStage.DISCOVERY,
                AttackStage.PRIVILEGE_ESCALATION
            ],
            AttackStage.DISCOVERY: [
                AttackStage.LATERAL_MOVEMENT,
                AttackStage.COLLECTION
            ],
            AttackStage.LATERAL_MOVEMENT: [
                AttackStage.COLLECTION,
                AttackStage.DISCOVERY,
                AttackStage.PRIVILEGE_ESCALATION
            ],
            AttackStage.COLLECTION: [
                AttackStage.COMMAND_AND_CONTROL,
                AttackStage.EXFILTRATION
            ],
            AttackStage.COMMAND_AND_CONTROL: [
                AttackStage.EXFILTRATION,
                AttackStage.LATERAL_MOVEMENT,
                AttackStage.COLLECTION
            ],
            AttackStage.EXFILTRATION: [
                AttackStage.IMPACT,
                AttackStage.COMMAND_AND_CONTROL
            ],
            AttackStage.IMPACT: []
        }
        return transitions
    
    def get_next_stages(self, current_stage) -> List[AttackStage]:
        """
        Получение списка доступных следующих стадий.
        
        Args:
            current_stage: Текущая стадия атаки
            
        Returns:
            Список возможных следующих стадий
        """
        if isinstance(current_stage, str):
            current_stage = AttackStage(current_stage)
        return self.transitions.get(current_stage, [])
    
    def get_valid_transitions(self, current_stage) -> List[AttackStage]:
        """
        Получение списка допустимых переходов из текущей стадии.
        
        Alias for get_next_stages for compatibility with RL environment.
        
        Args:
            current_stage: Текущая стадия атаки
            
        Returns:
            Список допустимых следующих стадий
        """
        return self.get_next_stages(current_stage)
    
    def get_techniques_for_stage(self, stage) -> Dict:
        """
        Получение техник MITRE ATT&CK для заданной стадии.
        
        Args:
            stage: Стадия атаки (AttackStage или строка)
            
        Returns:
            Словарь с техниками и описаниями:
            {
                'techniques': ['T1566', 'T1078', ...],
                'descriptions': {'T1566': 'Phishing', ...}
            }
        """
        if isinstance(stage, str):
            stage = AttackStage(stage)
        
        mitre_data = self._load_mitre_data()
        return mitre_data.get(stage.value, {'techniques': [], 'descriptions': {}})
    
    def is_valid_transition(self, from_stage, to_stage: AttackStage) -> bool:
        """Проверка допустимости перехода между стадиями"""
        next_stages = self.get_next_stages(from_stage)
        return to_stage in next_stages
    
    def get_stage_index(self, stage) -> int:
        """Получение индекса стадии в последовательности"""
        if isinstance(stage, str):
            stage = AttackStage(stage)
        return self.stages.index(stage)
    
    def __repr__(self):
        return f"AttackStageGraph(stages={len(self.stages)}, transitions={sum(len(v) for v in self.transitions.values())})"


# Пример использования
if __name__ == "__main__":
    graph = AttackStageGraph()
    
    print("=== Attack Stage Graph ===")
    print(f"Всего стадий: {len(graph.stages)}")
    print(f"Всего переходов: {sum(len(v) for v in graph.transitions.values())}")
    print()
    
    # Демонстрация переходов
    print("=== Доступные переходы ===")
    for stage in AttackStage:
        next_stages = graph.get_next_stages(stage)
        print(f"{stage.value}: {[s.value for s in next_stages]}")
    
    print()
    print("=== Техники для стадий ===")
    for stage in AttackStage:
        data = graph.get_techniques_for_stage(stage)
        if data['techniques']:
            print(f"{stage.value}: {data['techniques']}")
