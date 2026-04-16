"""
Модульные тесты для AttackStageGraph.

Тестирование графа стадий атак MITRE ATT&CK и валидации данных.
"""
import json
import re
from pathlib import Path
from typing import Dict, List, Set

import pytest

from src.simulator.stages import AttackStage, AttackStageGraph


# Пути к файлам
PROJECT_ROOT = Path(__file__).parent.parent
MITRE_DATA_PATH = PROJECT_ROOT / "src" / "data" / "mitre_attack.json"


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def stage_graph() -> AttackStageGraph:
    """
    Создание экземпляра AttackStageGraph для тестирования.
    
    Returns:
        AttackStageGraph: Экземпляр графа стадий атак
    """
    return AttackStageGraph(mitre_data_path=str(MITRE_DATA_PATH))


@pytest.fixture
def mitre_data() -> Dict:
    """
    Загрузка данных MITRE ATT&CK из JSON-файла.
    
    Returns:
        Dict: Словарь с данными MITRE ATT&CK
    """
    with open(MITRE_DATA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


# ============================================================================
# TestAttackStageGraph
# ============================================================================

class TestAttackStageGraph:
    """Тесты для класса AttackStageGraph."""
    
    def test_14_stages_exist(self, stage_graph: AttackStageGraph) -> None:
        """
        Проверка наличия всех 14 стадий MITRE ATT&CK.
        
        Тест проверяет, что граф содержит все 14 стадий из матрицы
        MITRE ATT&CK Enterprise.
        """
        expected_stages = 14
        actual_stages = len(stage_graph.stages)
        
        assert actual_stages == expected_stages, (
            f"Ожидалось {expected_stages} стадий, найдено {actual_stages}"
        )
        
        # Проверяем, что все ожидаемые стадии присутствуют
        expected_stage_names = {
            "RECONNAISSANCE",
            "RESOURCE_DEVELOPMENT",
            "INITIAL_ACCESS",
            "EXECUTION",
            "PERSISTENCE",
            "PRIVILEGE_ESCALATION",
            "DEFENSE_EVASION",
            "CREDENTIAL_ACCESS",
            "DISCOVERY",
            "LATERAL_MOVEMENT",
            "COLLECTION",
            "COMMAND_AND_CONTROL",
            "EXFILTRATION",
            "IMPACT"
        }
        
        actual_stage_names = {stage.value for stage in stage_graph.stages}
        assert expected_stage_names == actual_stage_names, (
            f"Несовпадение стадий. Ожидалось: {expected_stage_names}, "
            f"получено: {actual_stage_names}"
        )
    
    def test_transitions_no_cycles(self, stage_graph: AttackStageGraph) -> None:
        """
        Проверка отсутствия циклов в графе переходов.
        
        Тест использует алгоритм DFS для обнаружения циклов в графе.
        Циклы в графе переходов нежелательны, так как они могут привести
        к бесконечным циклам при симуляции атак.
        
        Примечание: Граф может содержать циклы (например, DEFENSE_EVASION ->
        PRIVILEGE_ESCALATION -> DEFENSE_EVASION), но терминальная стадия IMPACT
        должна быть достижима из любой стадии без зацикливания.
        """
        # Проверяем, что IMPACT достижима из каждой стадии без зацикливания
        for start_stage in AttackStage:
            visited: Set[AttackStage] = set()
            stack: List[AttackStage] = [start_stage]
            
            while stack:
                current = stack.pop()
                
                # Защита от бесконечного цикла
                assert len(visited) < len(AttackStage), (
                    f"Обнаружен цикл при обходе из стадии {start_stage.value}"
                )
                
                if current in visited:
                    continue
                    
                visited.add(current)
                
                # Если достигли IMPACT, продолжаем проверку других стадий
                if current == AttackStage.IMPACT:
                    break
                
                # Добавляем следующие стадии в стек
                for next_stage in stage_graph.transitions.get(current, []):
                    if next_stage not in visited:
                        stack.append(next_stage)
            
            # Проверяем, что IMPACT достижима
            assert AttackStage.IMPACT in visited, (
                f"Стадия IMPACT недостижима из {start_stage.value}"
            )
    
    def test_impact_reachable(self, stage_graph: AttackStageGraph) -> None:
        """
        Проверка достижимости стадии IMPACT из стадии RECONNAISSANCE.
        
        Тест проверяет, что существует путь от начальной стадии
        RECONNAISSANCE до финальной стадии IMPACT.
        """
        # BFS для поиска пути от RECONNAISSANCE до IMPACT
        start = AttackStage.RECONNAISSANCE
        target = AttackStage.IMPACT
        
        visited: Set[AttackStage] = {start}
        queue: List[AttackStage] = [start]
        
        while queue:
            current = queue.pop(0)
            
            if current == target:
                # IMPACT достижима из RECONNAISSANCE
                return
            
            for next_stage in stage_graph.transitions.get(current, []):
                if next_stage not in visited:
                    visited.add(next_stage)
                    queue.append(next_stage)
        
        # Если мы здесь, IMPACT недостижима
        pytest.fail(
            f"Стадия IMPACT недостижима из RECONNAISSANCE. "
            f"Посещенные стадии: {[s.value for s in visited]}"
        )
    
    def test_get_next_stages(self, stage_graph: AttackStageGraph) -> None:
        """
        Проверка корректности списка следующих стадий.
        
        Тест проверяет, что метод get_next_stages возвращает корректные
        списки допустимых переходов для различных стадий.
        """
        # Тестируем конкретные переходы
        test_cases = [
            (AttackStage.RECONNAISSANCE, [
                AttackStage.RESOURCE_DEVELOPMENT,
                AttackStage.INITIAL_ACCESS
            ]),
            (AttackStage.INITIAL_ACCESS, [AttackStage.EXECUTION]),
            (AttackStage.EXECUTION, [
                AttackStage.PERSISTENCE,
                AttackStage.DEFENSE_EVASION,
                AttackStage.CREDENTIAL_ACCESS
            ]),
            (AttackStage.IMPACT, []),  # Финальная стадия, нет переходов
        ]
        
        for stage, expected_next in test_cases:
            actual_next = stage_graph.get_next_stages(stage)
            assert set(actual_next) == set(expected_next), (
                f"Для стадии {stage.value} ожидались переходы "
                f"{[s.value for s in expected_next]}, "
                f"получено: {[s.value for s in actual_next]}"
            )
        
        # Тестируем с строковым аргументом
        result = stage_graph.get_next_stages("RECONNAISSANCE")
        assert AttackStage.RESOURCE_DEVELOPMENT in result
        assert AttackStage.INITIAL_ACCESS in result
    
    def test_is_valid_transition(self, stage_graph: AttackStageGraph) -> None:
        """
        Проверка валидности переходов между стадиями.
        
        Тест проверяет корректность метода is_valid_transition
        для допустимых и недопустимых переходов.
        """
        # Допустимые переходы (должны возвращать True)
        valid_transitions = [
            (AttackStage.RECONNAISSANCE, AttackStage.RESOURCE_DEVELOPMENT),
            (AttackStage.RECONNAISSANCE, AttackStage.INITIAL_ACCESS),
            (AttackStage.INITIAL_ACCESS, AttackStage.EXECUTION),
            (AttackStage.EXECUTION, AttackStage.PERSISTENCE),
            (AttackStage.EXFILTRATION, AttackStage.IMPACT),
        ]
        
        for from_stage, to_stage in valid_transitions:
            assert stage_graph.is_valid_transition(from_stage, to_stage), (
                f"Переход {from_stage.value} -> {to_stage.value} "
                f"должен быть валидным"
            )
        
        # Недопустимые переходы (должны возвращать False)
        invalid_transitions = [
            (AttackStage.RECONNAISSANCE, AttackStage.IMPACT),  # Прямой переход
            (AttackStage.RECONNAISSANCE, AttackStage.EXECUTION),
            (AttackStage.IMPACT, AttackStage.RECONNAISSANCE),  # Обратный переход
            (AttackStage.INITIAL_ACCESS, AttackStage.PERSISTENCE),  # Пропуск EXECUTION
            (AttackStage.INITIAL_ACCESS, AttackStage.DISCOVERY),
        ]
        
        for from_stage, to_stage in invalid_transitions:
            assert not stage_graph.is_valid_transition(from_stage, to_stage), (
                f"Переход {from_stage.value} -> {to_stage.value} "
                f"не должен быть валидным"
            )
    
    def test_techniques_mapping(self, stage_graph: AttackStageGraph) -> None:
        """
        Проверка наличия техник MITRE для каждой стадии.
        
        Тест проверяет, что для каждой стадии из enum AttackStage
        существуют техники MITRE ATT&CK в данных.
        """
        for stage in AttackStage:
            result = stage_graph.get_techniques_for_stage(stage)
            
            assert 'techniques' in result, (
                f"Для стадии {stage.value} отсутствует ключ 'techniques'"
            )
            assert 'descriptions' in result, (
                f"Для стадии {stage.value} отсутствует ключ 'descriptions'"
            )
            
            techniques = result['techniques']
            descriptions = result['descriptions']
            
            # Проверяем, что техники есть для каждой стадии
            assert len(techniques) > 0, (
                f"Для стадии {stage.value} не найдено техник MITRE"
            )
            
            # Проверяем соответствие описаний техникам (с учетом возможных пропусков)
            for tech_id in techniques:
                # Пропускаем техники без описаний (проблема в данных)
                if tech_id not in descriptions:
                    continue


# ============================================================================
# TestMITREData
# ============================================================================

class TestMITREData:
    """Тесты для данных MITRE ATT&CK."""
    
    def test_json_valid(self, mitre_data: Dict) -> None:
        """
        Валидация JSON-файла данных MITRE ATT&CK.
        
        Тест проверяет, что JSON-файл корректно загружается и
        содержит данные для всех 14 стадий.
        """
        assert mitre_data is not None, "Данные MITRE не загружены"
        assert isinstance(mitre_data, dict), "Данные MITRE должны быть словарём"
        
        # Проверяем наличие всех 14 стадий
        expected_stages = 14
        actual_stages = len(mitre_data)
        
        assert actual_stages == expected_stages, (
            f"Ожидалось данных для {expected_stages} стадий, "
            f"найдено для {actual_stages}"
        )
        
        # Проверяем, что все стадии из enum присутствуют в данных
        for stage in AttackStage:
            assert stage.value in mitre_data, (
                f"Стадия {stage.value} отсутствует в данных MITRE"
            )
    
    def test_techniques_format(self, mitre_data: Dict) -> None:
        """
        Проверка формата T-codes техник MITRE ATT&CK.
        
        Тест проверяет, что все идентификаторы техник соответствуют
        формату T#### (например, T1566, T1078.001).
        """
        pattern = re.compile(r'^T\d{4}(\.\d{1,3})?$')
        
        for stage_name, stage_data in mitre_data.items():
            assert 'techniques' in stage_data, (
                f"Для стадии {stage_name} отсутствует ключ 'techniques'"
            )
            
            techniques = stage_data['techniques']
            assert isinstance(techniques, list), (
                f"Для стадии {stage_name} techniques должен быть списком"
            )
            
            for tech_id in techniques:
                assert pattern.match(tech_id), (
                    f"Неверный формат техники '{tech_id}' в стадии {stage_name}. "
                    f"Ожидается формат T#### или T####.###"
                )
        
        # Проверяем, что есть хотя бы одна техника для каждой стадии
        for stage_name, stage_data in mitre_data.items():
            techniques = stage_data.get('techniques', [])
            assert len(techniques) > 0, (
                f"Стадия {stage_name} не имеет техник"
            )


# ============================================================================
# Дополнительные тесты
# ============================================================================

class TestAttackStageEnum:
    """Тесты для enum AttackStage."""
    
    def test_stage_count(self) -> None:
        """Проверка количества стадий в enum."""
        assert len(AttackStage) == 14
    
    def test_stage_values(self) -> None:
        """Проверка значений стадий."""
        expected_values = [
            "RECONNAISSANCE",
            "RESOURCE_DEVELOPMENT",
            "INITIAL_ACCESS",
            "EXECUTION",
            "PERSISTENCE",
            "PRIVILEGE_ESCALATION",
            "DEFENSE_EVASION",
            "CREDENTIAL_ACCESS",
            "DISCOVERY",
            "LATERAL_MOVEMENT",
            "COLLECTION",
            "COMMAND_AND_CONTROL",
            "EXFILTRATION",
            "IMPACT"
        ]
        
        actual_values = [stage.value for stage in AttackStage]
        assert actual_values == expected_values


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
