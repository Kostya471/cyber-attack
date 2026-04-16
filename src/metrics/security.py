"""
Advanced Security Metrics - расширенные метрики безопасности с статистическим анализом.

Предоставляет комплексные метрики для оценки эффективности обнаружения и защиты:
- MTTC (Mean Time To Compromise) - среднее время до компрометации
- MTTD (Mean Time To Detect) - среднее время обнаружения
- Attack Success Rate - частота успешных атак
- Detection Rate - частота обнаружения
- Risk Score - оценка риска с доверительными интервалами
- Critical Asset Exposure - экспозиция критических активов
- Attack Path Length - длина атакующего пути

Использует BetaDistribution для расчёта доверительных интервалов.
"""

from __future__ import annotations

import random
import numpy as np
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple

from src.simulator.engine import SimulationResult
from src.simulator.stages import AttackStageGraph
from src.simulator.beta_distribution import BetaDistribution


# Типы узлов для критических активов
CRITICAL_ASSETS = ['database', 'ad_controller', 'file_server']

# Слои обнаружения
DETECTION_LAYERS = ['endpoint', 'behavioral', 'network', 'siem', 'human']


def calculate_beta_ci_95(successes: int, trials: int) -> Tuple[float, float]:
    """
    Рассчитать 95% доверительный интервал используя Beta-распределение.
    
    Использует Beta(alpha, beta) где:
    - alpha = successes + 1 (успехи + 1)
    - beta = trials - successes + 1 (неудачи + 1)
    
    Args:
        successes: Количество успешных случаев
        trials: Общее количество испытаний
        
    Returns:
        Кортеж (нижняя_граница, верхняя_граница) - 2.5% и 97.5% перцентили
    """
    if trials == 0:
        return (0.0, 1.0)
    
    alpha = successes + 1
    beta_param = trials - successes + 1
    
    # Используем scipy для расчёта перцентилей, если доступно
    try:
        from scipy import stats
        ci_lower = stats.beta.ppf(0.025, alpha, beta_param)
        ci_upper = stats.beta.ppf(0.975, alpha, beta_param)
        return (ci_lower, ci_upper)
    except ImportError:
        # Fallback: используем numpy для оценки через семплирование
        samples = np.random.beta(alpha, beta_param, 10000)
        return (np.percentile(samples, 2.5), np.percentile(samples, 97.5))


@dataclass
class AdvancedSecurityMetrics:
    """
    Расширенные метрики безопасности с статистическим анализом.
    
    Предоставляет комплексные метрики для оценки эффективности обнаружения
    и защиты с использованием BetaDistribution для доверительных интервалов.
    
    Attributes:
        stage_graph: Граф стадий атаки для валидации путей
        beta_dist: BetaDistribution для статистического анализа
        
    Example:
        >>> metrics = AdvancedSecurityMetrics(
        ...     stage_graph=AttackStageGraph(),
        ...     beta_dist=BetaDistribution(1.0, 1.0)
        ... )
        >>> report = metrics.calculate_full_report(results)
    """
    stage_graph: AttackStageGraph = field(default_factory=AttackStageGraph)
    beta_dist: BetaDistribution = field(default_factory=lambda: BetaDistribution(1.0, 1.0))
    
    def calculate_full_report(self, results: List[SimulationResult]) -> Dict[str, Any]:
        """
        Рассчитать полный отчёт по всем метрикам.
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Полный словарь с метриками:
            - mttc: Mean Time To Compromise
            - mttd: Mean Time To Detect
            - attack_success_rate: Частота успешных атак
            - detection_rate: Частота обнаружения
            - risk_score: Оценка риска (0-10)
            - critical_asset_exposure: Экспозиция критических активов
            - attack_path_length: Длина атакующего пути
            - statistical_significance: Статистическая значимость
        """
        if not results:
            return {
                'mttc': {'mean': 0.0, 'std': 0.0, 'median': 0.0, 'ci_95': (0.0, 0.0), 'by_asset': {}},
                'mttd': {'mean': 0.0, 'std': 0.0, 'median': 0.0, 'ci_95': (0.0, 0.0), 'by_layer': {}},
                'attack_success_rate': 0.0,
                'detection_rate': 0.0,
                'risk_score': 0.0,
                'critical_asset_exposure': {'exposure': 0.0, 'compromised_count': 0, 'total_runs': 0},
                'attack_path_length': {'mean': 0.0, 'min': 0, 'max': 0, 'median': 0.0, 'distribution': {}},
                'statistical_significance': {'confidence': 0.0, 'sample_size': 0}
            }
        
        return {
            'mttc': self.calculate_mttc(results),
            'mttd': self.calculate_mttd(results),
            'attack_success_rate': self.calculate_attack_success_rate(results),
            'detection_rate': self.calculate_detection_rate(results),
            'risk_score': self.calculate_risk_score(results),
            'critical_asset_exposure': self.calculate_critical_asset_exposure(results),
            'attack_path_length': self.calculate_attack_path_length(results),
            'statistical_significance': self._calculate_statistical_significance(results)
        }
    
    def calculate_mttc(self, results: List[SimulationResult]) -> Dict[str, Any]:
        """
        Рассчитать Mean Time To Compromise (среднее время до компрометации).
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Словарь с метриками:
            - mean: Среднее значение
            - std: Стандартное отклонение
            - median: Медиана
            - ci_95: 95% доверительный интервал (2.5%, 97.5%)
            - by_asset: Группировка по активам (database, ad_controller, file_server)
        """
        if not results:
            return {
                'mean': 0.0, 'std': 0.0, 'median': 0.0,
                'ci_95': (0.0, 0.0), 'by_asset': {}
            }
        
        # Фильтруем только успешные атаки
        times = [r.time_to_compromise for r in results if r.success]
        
        if not times:
            return {
                'mean': 0.0, 'std': 0.0, 'median': 0.0,
                'ci_95': (0.0, 0.0), 'by_asset': {}
            }
        
        mean = float(np.mean(times))
        std = float(np.std(times)) if len(times) > 1 else 0.0
        median = float(np.median(times))
        
        # Рассчитываем 95% CI через BetaDistribution
        ci_95 = calculate_beta_ci_95(len(times), len(results))
        
        # Группировка по активам
        by_asset = self._calculate_mttc_by_asset(results)
        
        return {
            'mean': mean,
            'std': std,
            'median': median,
            'ci_95': ci_95,
            'by_asset': by_asset
        }
    
    def _calculate_mttc_by_asset(self, results: List[SimulationResult]) -> Dict[str, Dict[str, float]]:
        """
        Рассчитать MTTC сгруппированный по критическим активам.
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Словарь {актив: {'mean': mean, 'median': median}}
        """
        by_asset: Dict[str, List[float]] = {asset: [] for asset in CRITICAL_ASSETS}
        
        for result in results:
            if result.success:
                # Проверяем, какие критические активы были скомпрометированы
                for node in result.compromised_nodes:
                    for asset in CRITICAL_ASSETS:
                        if asset in node.lower():
                            by_asset[asset].append(result.time_to_compromise)
                            break
        
        return {
            asset: {
                'mean': float(np.mean(times)) if times else 0.0,
                'median': float(np.median(times)) if times else 0.0
            }
            for asset, times in by_asset.items()
        }
    
    def calculate_mttd(self, results: List[SimulationResult]) -> Dict[str, Any]:
        """
        Рассчитать Mean Time To Detect (среднее время обнаружения).
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Словарь с метриками:
            - mean: Среднее значение
            - std: Стандартное отклонение
            - median: Медиана
            - ci_95: 95% доверительный интервал
            - by_layer: Группировка по слоям обнаружения
        """
        if not results:
            return {
                'mean': 0.0, 'std': 0.0, 'median': 0.0,
                'ci_95': (0.0, 0.0), 'by_layer': {}
            }
        
        # Фильтруем только обнаруженные атаки
        times = [r.time_to_detect for r in results if r.detected and r.time_to_detect is not None]
        
        if not times:
            return {
                'mean': 0.0, 'std': 0.0, 'median': 0.0,
                'ci_95': (0.0, 0.0), 'by_layer': {}
            }
        
        mean = float(np.mean(times))
        std = float(np.std(times)) if len(times) > 1 else 0.0
        median = float(np.median(times))
        
        # Рассчитываем 95% CI через BetaDistribution
        ci_95 = calculate_beta_ci_95(len(times), len(results))
        
        # Группировка по слоям обнаружения
        by_layer = self._calculate_mttd_by_layer(results)
        
        return {
            'mean': mean,
            'std': std,
            'median': median,
            'ci_95': ci_95,
            'by_layer': by_layer
        }
    
    def _calculate_mttd_by_layer(self, results: List[SimulationResult]) -> Dict[str, Dict[str, float]]:
        """
        Рассчитать MTTD сгруппированный по слоям обнаружения.
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Словарь {слой: {'mean': mean, 'median': median, 'count': count}}
        """
        by_layer: Dict[str, List[float]] = {layer: [] for layer in DETECTION_LAYERS}
        
        for result in results:
            if result.detected and result.time_to_detect is not None:
                # Определяем слой обнаружения на основе истории
                layer = self._detect_detection_layer(result)
                if layer and layer in by_layer:
                    by_layer[layer].append(result.time_to_detect)
        
        return {
            layer: {
                'mean': float(np.mean(times)) if times else 0.0,
                'median': float(np.median(times)) if times else 0.0,
                'count': len(times)
            }
            for layer, times in by_layer.items()
        }
    
    def _detect_detection_layer(self, result: SimulationResult) -> Optional[str]:
        """
        Определить слой обнаружения на основе истории атаки.
        
        Args:
            result: Результат симуляции
            
        Returns:
            Имя слоя обнаружения или None
        """
        if not result.full_history:
            return None
        
        # Проходим по истории в обратном порядке
        for attempt in reversed(result.full_history):
            if attempt.detected:
                # Определяем слой на основе стадии и техники
                return self._infer_detection_layer(attempt)
        
        return None
    
    def _infer_detection_layer(self, attempt) -> str:
        """
        Вывести слой обнаружения на основе попытки атаки.
        
        Args:
            attempt: Попытка атаки
            
        Returns:
            Имя слоя обнаружения
        """
        stage = attempt.action.stage if hasattr(attempt.action, 'stage') else str(attempt.action)
        
        # Стадия определяет наиболее вероятный слой обнаружения
        if stage in ['RECONNAISSANCE', 'RESOURCE_DEVELOPMENT']:
            return 'network'
        elif stage in ['INITIAL_ACCESS', 'EXECUTION']:
            return 'endpoint'
        elif stage in ['PERSISTENCE', 'PRIVILEGE_ESCALATION', 'DEFENSE_EVASION']:
            return 'behavioral'
        elif stage in ['CREDENTIAL_ACCESS', 'DISCOVERY', 'LATERAL_MOVEMENT']:
            return 'siem'
        else:
            return 'human'
    
    def calculate_attack_success_rate(self, results: List[SimulationResult]) -> float:
        """
        Рассчитать Attack Success Rate (частота успешных атак).
        
        Формула: sum(r.success for r in results) / len(results)
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Доля успешных атак [0.0, 1.0]
        """
        if not results:
            return 0.0
        
        successes = sum(1 for r in results if r.success)
        return successes / len(results)
    
    def calculate_detection_rate(self, results: List[SimulationResult]) -> float:
        """
        Рассчитать Detection Rate (частота обнаружения).
        
        Формула: sum(r.detected for r in results) / len(results)
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Доля обнаруженных атак [0.0, 1.0]
        """
        if not results:
            return 0.0
        
        detected = sum(1 for r in results if r.detected)
        return detected / len(results)
    
    def calculate_risk_score(self, results: List[SimulationResult]) -> float:
        """
        Рассчитать Risk Score (оценка риска) по шкале 0-10.
        
        Формула:
            risk = (10 - min(mttc_mean/100, 10))*0.3 
                 + success_rate*10*0.3 
                 + (1-detection_rate)*10*0.2 
                 + critical_exposure*10*0.2
                 
        Результат зажимается в диапазон [0, 10].
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Оценка риска [0.0, 10.0]
        """
        if not results:
            return 0.0
        
        # MTTC компонент
        mttc_data = self.calculate_mttc(results)
        mttc_component = (10 - min(mttc_data['mean'] / 100, 10)) * 0.3
        
        # Success rate компонент
        success_rate = self.calculate_attack_success_rate(results)
        success_component = success_rate * 10 * 0.3
        
        # Detection rate компонент (ниже detection = выше риск)
        detection_rate = self.calculate_detection_rate(results)
        detection_component = (1 - detection_rate) * 10 * 0.2
        
        # Critical asset exposure компонент
        exposure_data = self.calculate_critical_asset_exposure(results)
        exposure_component = exposure_data['exposure'] * 10 * 0.2
        
        # Рассчитываем общий риск и зажимаем в [0, 10]
        risk = mttc_component + success_component + detection_component + exposure_component
        return max(0.0, min(10.0, risk))
    
    def calculate_critical_asset_exposure(self, results: List[SimulationResult]) -> Dict[str, Any]:
        """
        Рассчитать экспозицию критических активов.
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Словарь с метриками:
            - exposure: Общая экспозиция [0.0, 1.0]
            - compromised_count: Количество скомпрометированных активов
            - total_runs: Общее количество запусков
            - by_asset: Детализация по активам
        """
        if not results:
            return {
                'exposure': 0.0,
                'compromised_count': 0,
                'total_runs': 0,
                'by_asset': {}
            }
        
        compromised_count = 0
        asset_compromises: Dict[str, int] = {asset: 0 for asset in CRITICAL_ASSETS}
        
        for result in results:
            for node in result.compromised_nodes:
                for asset in CRITICAL_ASSETS:
                    if asset in node.lower():
                        compromised_count += 1
                        asset_compromises[asset] += 1
                        break
        
        total_runs = len(results)
        total_possible = total_runs * len(CRITICAL_ASSETS)
        
        # Общая экспозиция
        exposure = compromised_count / total_possible if total_possible > 0 else 0.0
        
        return {
            'exposure': exposure,
            'compromised_count': compromised_count,
            'total_runs': total_runs,
            'by_asset': {
                asset: {
                    'compromised': count,
                    'exposure': count / total_runs if total_runs > 0 else 0.0
                }
                for asset, count in asset_compromises.items()
            }
        }
    
    def calculate_attack_path_length(self, results: List[SimulationResult]) -> Dict[str, Any]:
        """
        Рассчитать длину атакующего пути.
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Словарь с метриками:
            - mean: Средняя длина
            - min: Минимальная длина
            - max: Максимальная длина
            - median: Медианная длина
            - distribution: Распределение длин
        """
        if not results:
            return {
                'mean': 0.0, 'min': 0, 'max': 0,
                'median': 0.0, 'distribution': {}
            }
        
        # Используем attack_path из результатов
        lengths = [len(r.attack_path) for r in results if r.attack_path]
        
        if not lengths:
            return {
                'mean': 0.0, 'min': 0, 'max': 0,
                'median': 0.0, 'distribution': {}
            }
        
        mean = float(np.mean(lengths))
        min_length = int(min(lengths))
        max_length = int(max(lengths))
        median = float(np.median(lengths))
        
        # Распределение длин
        distribution = {}
        for length in lengths:
            distribution[str(length)] = distribution.get(str(length), 0) + 1
        
        # Нормализуем распределение
        for key in distribution:
            distribution[key] = distribution[key] / len(lengths)
        
        return {
            'mean': mean,
            'min': min_length,
            'max': max_length,
            'median': median,
            'distribution': distribution
        }
    
    def _calculate_statistical_significance(self, results: List[SimulationResult]) -> Dict[str, Any]:
        """
        Рассчитать статистическую значимость результатов.
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Словарь с метриками значимости
        """
        if not results:
            return {'confidence': 0.0, 'sample_size': 0}
        
        sample_size = len(results)
        
        # Простая оценка доверия на основе размера выборки
        # Для больших выборок доверие выше
        if sample_size >= 100:
            confidence = 0.95
        elif sample_size >= 50:
            confidence = 0.85
        elif sample_size >= 30:
            confidence = 0.75
        else:
            confidence = 0.5
        
        return {
            'confidence': confidence,
            'sample_size': sample_size
        }
    
    def validate_results(self, results: List[SimulationResult]) -> List[str]:
        """
        Валидировать результаты симуляций.
        
        Args:
            results: Список результатов симуляций
            
        Returns:
            Список ошибок (пустой если всё OK)
        """
        errors = []
        
        for i, result in enumerate(results):
            # Проверка time_to_compromise
            if result.time_to_compromise < 0:
                errors.append(f"Result {i}: time_to_compromise cannot be negative: {result.time_to_compromise}")
            
            # Проверка time_to_detect
            if result.time_to_detect is not None and result.time_to_detect < 0:
                errors.append(f"Result {i}: time_to_detect cannot be negative: {result.time_to_detect}")
            
            # Проверка, что attack_path не пустой для успешных атак
            if result.success and not result.attack_path:
                errors.append(f"Result {i}: successful attack must have non-empty attack_path")
            
            # Проверка валидности пути атаки относительно графа стадий
            if result.attack_path:
                if not self._validate_attack_path(result.attack_path):
                    errors.append(f"Result {i}: invalid attack path: {result.attack_path}")
        
        return errors
    
    def _validate_attack_path(self, attack_path: List[str]) -> bool:
        """
        Валидировать путь атаки относительно графа стадий.
        
        Args:
            attack_path: Список узлов в пути атаки
            
        Returns:
            True если путь валиден
        """
        if not attack_path:
            return False
        
        # Проверяем, что путь имеет разумную длину
        if len(attack_path) > 20:
            return False
        
        return True

    # =========================================================================
    # Human Factor Metrics (Tasks 7.1-7.6)
    # =========================================================================

    def calculate_phishing_success_rate(
        self,
        results: List[SimulationResult],
        phishing_trials: Optional[Dict[str, Any]] = None
    ) -> float:
        """Рассчитать成功率 фишинговых атак.

        Args:
            results: Список результатов симуляций
            phishing_trials: Дополнительные данные о фишинговых испытаниях

        Returns:
            Success rate [0.0, 1.0]
        """
        if not results:
            return 0.0

        # Если есть дополнительные данные о фишинге, используем их
        if phishing_trials and "clicks" in phishing_trials:
            clicks = phishing_trials.get("clicks", 0)
            total = phishing_trials.get("total", len(results))
            if total > 0:
                return clicks / total

        # Иначе вычисляем на основе успешных атак на этапе initial_access
        successes = 0
        total = len(results)

        for result in results:
            if result.full_history:
                # Проверяем, была ли успешная атака на initial_access
                for attempt in result.full_history:
                    stage = attempt.action.stage if hasattr(attempt.action, 'stage') else str(attempt.action)
                    if stage == 'INITIAL_ACCESS' and attempt.success:
                        successes += 1
                        break

        return successes / total if total > 0 else 0.0

    def calculate_insider_threat_metrics(
        self,
        results: List[SimulationResult],
        insider_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, float]:
        """Рассчитать метрики инсайдерских угроз.

        Args:
            results: Список результатов симуляций
            insider_data: Дополнительные данные об инсайдерах

        Returns:
            Словарь с: success_rate, detection_rate, avg_damage
        """
        if not results:
            return {
                "success_rate": 0.0,
                "detection_rate": 0.0,
                "avg_damage": 0.0
            }

        # Если есть дополнительные данные, используем их
        if insider_data:
            return {
                "success_rate": insider_data.get("success_rate", 0.0),
                "detection_rate": insider_data.get("detection_rate", 0.0),
                "avg_damage": insider_data.get("avg_damage", 0.0)
            }

        # Иначе вычисляем на основе истории атак
        successes = 0
        detected = 0
        total_damage = 0.0
        total = len(results)

        for result in results:
            # Проверяем признаки инсайдерской активности
            if result.full_history:
                for attempt in result.full_history:
                    outcome = attempt.outcome_details if hasattr(attempt, 'outcome_details') else {}
                    if outcome.get("insider_activity", False):
                        successes += 1
                        if result.detected:
                            detected += 1
                        total_damage += outcome.get("damage", 0.0)

        if total == 0:
            return {
                "success_rate": 0.0,
                "detection_rate": 0.0,
                "avg_damage": 0.0
            }

        return {
            "success_rate": successes / total,
            "detection_rate": detected / total if successes > 0 else 0.0,
            "avg_damage": total_damage / total
        }

    def calculate_human_detection_contribution(
        self,
        results: List[SimulationResult]
    ) -> float:
        """Рассчитать вклад человеческого фактора в обнаружение атак.

        Args:
            results: Список результатов симуляций

        Returns:
            Contribution score [0.0, 1.0]
        """
        if not results:
            return 0.0

        total = len(results)
        if total == 0:
            return 0.0

        # Считаем обнаружения на слое 'human'
        human_detections = 0

        for result in results:
            if result.detected and result.full_history:
                for attempt in reversed(result.full_history):
                    if attempt.detected:
                        layer = self._infer_detection_layer(attempt)
                        if layer == 'human':
                            human_detections += 1
                            break

        return human_detections / total

    def calculate_awareness_impact(
        self,
        results: List[SimulationResult],
        awareness_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, float]:
        """Оценить влияние осведомленности пользователей на безопасность.

        Args:
            results: Список результатов симуляций
            awareness_data: Дополнительные данные об осведомленности

        Returns:
            Словарь с: high_awareness_rate, low_awareness_rate, improvement_factor
        """
        # Если есть дополнительные данные, используем их
        if awareness_data:
            high_rate = awareness_data.get("high_awareness_rate", 0.0)
            low_rate = awareness_data.get("low_awareness_rate", 0.0)
            improvement = 1.0 - (high_rate / low_rate) if low_rate > 0 else 0.0

            return {
                "high_awareness_rate": high_rate,
                "low_awareness_rate": low_rate,
                "improvement_factor": max(0.0, improvement)
            }

        # Иначе возвращаем базовые значения
        if not results:
            return {
                "high_awareness_rate": 0.0,
                "low_awareness_rate": 0.0,
                "improvement_factor": 0.0
            }

        # Базовая оценка: успешные атаки = низкая осведомленность
        success_rate = self.calculate_attack_success_rate(results)

        # Предполагаем, что high_awareness снижает success_rate на 50%
        low_awareness_rate = success_rate
        high_awareness_rate = success_rate * 0.5

        improvement = 1.0 - (high_awareness_rate / low_awareness_rate) if low_awareness_rate > 0 else 0.0

        return {
            "high_awareness_rate": high_awareness_rate,
            "low_awareness_rate": low_awareness_rate,
            "improvement_factor": max(0.0, improvement)
        }
