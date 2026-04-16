"""
Security Metrics - метрики безопасности для симулятора кибер-атак.

Предоставляет метрики для оценки эффективности обнаружения и защиты:
- MTTD (Mean Time To Detect) - среднее время обнаружения
- MTTR (Mean Time To Respond) - среднее время реагирования
- Detection Rate - частота обнаружения
- Attack Success Rate - успешность атак
- Risk Score - оценка риска
- Coverage - покрытие обнаружения по стадиям MITRE
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum

from pydantic import BaseModel, field_validator, Field, ConfigDict

from src.simulator.attack_state import AttackAttempt, AttackState
from src.simulator.stages import AttackStage


class MetricType(str, Enum):
    """Типы метрик безопасности"""
    MTTD = "mttd"  # Mean Time To Detect
    MTTR = "mttr"  # Mean Time To Respond
    DETECTION_RATE = "detection_rate"
    ATTACK_SUCCESS_RATE = "attack_success_rate"
    FALSE_POSITIVE_RATE = "false_positive_rate"
    RISK_SCORE = "risk_score"
    COVERAGE = "coverage"
    ATTACK_CHAIN_LENGTH = "attack_chain_length"
    STAGE_DETECTION_RATE = "stage_detection_rate"


class MetricPeriod(str, Enum):
    """Период расчёта метрик"""
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    OVERALL = "overall"


class SecurityLevel(str, Enum):
    """Уровень безопасности на основе метрик"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    MINIMAL = "minimal"


@dataclass
class DetectionEvent:
    """Событие обнаружения атаки"""
    attempt_id: str
    stage: str
    technique: str
    detected_at: datetime
    attack_start_time: datetime
    response_time: Optional[timedelta] = None
    detection_method: str = "unknown"
    false_positive: bool = False


@dataclass
class SecurityMetric:
    """
    Базовая метрика безопасности.
    
    Attributes:
        metric_type: Тип метрики
        value: Значение метрики
        timestamp: Время расчёта метрики
        period: Период расчёта
        metadata: Дополнительные данные
    """
    metric_type: MetricType
    value: float
    timestamp: datetime = field(default_factory=datetime.now)
    period: MetricPeriod = MetricPeriod.OVERALL
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def validate_value(self) -> bool:
        """Валидация значения метрики"""
        if self.metric_type in [MetricType.DETECTION_RATE, 
                                 MetricType.ATTACK_SUCCESS_RATE,
                                 MetricType.FALSE_POSITIVE_RATE,
                                 MetricType.COVERAGE]:
            return 0.0 <= self.value <= 1.0
        elif self.metric_type in [MetricType.MTTD, MetricType.MTTR]:
            return self.value >= 0.0
        elif self.metric_type == MetricType.RISK_SCORE:
            return 0.0 <= self.value <= 100.0
        return True


class SecurityMetricsValidator(BaseModel):
    """Валидатор для метрик безопасности"""
    
    metric_type: MetricType
    value: float = Field(..., ge=0.0)
    period: MetricPeriod = MetricPeriod.OVERALL
    
    model_config = ConfigDict(use_enum_values=True)
    
    @field_validator("value", mode="before")
    @classmethod
    def validate_metric_value(cls, v, info):
        """Валидация значения в зависимости от типа метрики"""
        values = info.data
        metric_type = values.get("metric_type")
        
        if metric_type == MetricType.RISK_SCORE:
            if v > 100.0:
                raise ValueError(f"Risk score must be <= 100, got {v}")
        elif metric_type in [MetricType.DETECTION_RATE, 
                             MetricType.ATTACK_SUCCESS_RATE,
                             MetricType.FALSE_POSITIVE_RATE,
                             MetricType.COVERAGE]:
            if v > 1.0:
                raise ValueError(f"Rate must be <= 1.0, got {v}")
        elif metric_type in [MetricType.MTTD, MetricType.MTTR]:
            if v < 0:
                raise ValueError(f"Time metric cannot be negative, got {v}")
                
        return v


class SecurityMetricsCalculator:
    """
    Калькулятор метрик безопасности.
    
    Вычисляет метрики на основе данных о попытках атак и событиях обнаружения.
    """
    
    def __init__(self):
        self.detection_events: List[DetectionEvent] = []
        self.attack_attempts: List[AttackAttempt] = []
    
    def add_detection_event(self, event: DetectionEvent) -> None:
        """Добавить событие обнаружения"""
        self.detection_events.append(event)
    
    def add_attempt(self, attempt: AttackAttempt) -> None:
        """Добавить попытку атаки"""
        self.attack_attempts.append(attempt)
    
    def calculate_mttd(self, period: Optional[MetricPeriod] = None) -> float:
        """
        Рассчитать Mean Time To Detect (среднее время обнаружения).
        
        Returns:
            Среднее время в секундах
        """
        detected_events = [e for e in self.detection_events 
                          if not e.false_positive and e.response_time is not None]
        
        if not detected_events:
            return 0.0
        
        total_time = sum(e.response_time.total_seconds() for e in detected_events)
        return total_time / len(detected_events)
    
    def calculate_mttr(self, period: Optional[MetricPeriod] = None) -> float:
        """
        Рассчитать Mean Time To Respond (среднее время реагирования).
        
        Returns:
            Среднее время в секундах
        """
        return self.calculate_mttd(period)  # MTTR = MTTD для простоты
    
    def calculate_detection_rate(self, period: Optional[MetricPeriod] = None) -> float:
        """
        Рассчитать Detection Rate (частота обнаружения).
        
        Returns:
            Доля обнаруженных атак [0.0, 1.0]
        """
        if not self.attack_attempts:
            return 0.0
        
        # Используем detected флаг из attempt напрямую
        detected_count = sum(1 for a in self.attack_attempts if a.detected)
        
        return detected_count / len(self.attack_attempts)
    
    def calculate_attack_success_rate(self, period: Optional[MetricPeriod] = None) -> float:
        """
        Рассчитать Attack Success Rate (успешность атак).
        
        Returns:
            Доля успешных атак [0.0, 1.0]
        """
        if not self.attack_attempts:
            return 0.0
        
        successful = sum(1 for a in self.attack_attempts if a.success)
        return successful / len(self.attack_attempts)
    
    def calculate_false_positive_rate(self, period: Optional[MetricPeriod] = None) -> float:
        """
        Рассчитать False Positive Rate (частота ложных срабатываний).
        
        Returns:
            Доля ложных срабатываний [0.0, 1.0]
        """
        if not self.detection_events:
            return 0.0
        
        false_positives = sum(1 for e in self.detection_events if e.false_positive)
        return false_positives / len(self.detection_events)
    
    def calculate_stage_detection_rate(self) -> Dict[str, float]:
        """
        Рассчитать частоту обнаружения по стадиям MITRE.
        
        Returns:
            Словарь {стадия: частота обнаружения}
        """
        stage_attempts: Dict[str, List[AttackAttempt]] = {}
        stage_detected: Dict[str, int] = {}
        
        for attempt in self.attack_attempts:
            stage = attempt.action.stage
            if stage not in stage_attempts:
                stage_attempts[stage] = []
                stage_detected[stage] = 0
            stage_attempts[stage].append(attempt)
        
        # Используем detected флаг из attempt напрямую
        for stage, attempts in stage_attempts.items():
            detected = sum(1 for a in attempts if a.detected)
            stage_detected[stage] = detected / len(attempts) if attempts else 0.0
        
        return stage_detected
    
    def calculate_coverage(self) -> float:
        """
        Рассчитать Coverage (покрытие обнаружения по стадиям MITRE).
        
        Returns:
            Доля стадий с обнаружением [0.0, 1.0]
        """
        stage_detection = self.calculate_stage_detection_rate()
        
        if not stage_detection:
            return 0.0
        
        stages_with_detection = sum(1 for rate in stage_detection.values() if rate > 0)
        return stages_with_detection / len(stage_detection)
    
    def calculate_risk_score(self) -> float:
        """
        Рассчитать Risk Score (оценка риска).
        
        Формула: 100 * (1 - detection_rate) * attack_success_rate
        
        Returns:
            Оценка риска [0.0, 100.0]
        """
        detection_rate = self.calculate_detection_rate()
        success_rate = self.calculate_attack_success_rate()
        
        return 100.0 * (1.0 - detection_rate) * success_rate
    
    def get_security_level(self) -> SecurityLevel:
        """
        Определить уровень безопасности на основе метрик.
        
        Returns:
            Уровень безопасности
        """
        risk_score = self.calculate_risk_score()
        detection_rate = self.calculate_detection_rate()
        
        if risk_score >= 75 or detection_rate < 0.3:
            return SecurityLevel.CRITICAL
        elif risk_score >= 50 or detection_rate < 0.5:
            return SecurityLevel.HIGH
        elif risk_score >= 25 or detection_rate < 0.7:
            return SecurityLevel.MEDIUM
        elif risk_score >= 10 or detection_rate < 0.9:
            return SecurityLevel.LOW
        else:
            return SecurityLevel.MINIMAL
    
    def calculate_all_metrics(self) -> Dict[str, SecurityMetric]:
        """
        Рассчитать все метрики безопасности.
        
        Returns:
            Словарь всех метрик
        """
        return {
            "mttd": SecurityMetric(
                metric_type=MetricType.MTTD,
                value=self.calculate_mttd(),
                metadata={"unit": "seconds"}
            ),
            "mttr": SecurityMetric(
                metric_type=MetricType.MTTR,
                value=self.calculate_mttr(),
                metadata={"unit": "seconds"}
            ),
            "detection_rate": SecurityMetric(
                metric_type=MetricType.DETECTION_RATE,
                value=self.calculate_detection_rate(),
                metadata={"unit": "ratio"}
            ),
            "attack_success_rate": SecurityMetric(
                metric_type=MetricType.ATTACK_SUCCESS_RATE,
                value=self.calculate_attack_success_rate(),
                metadata={"unit": "ratio"}
            ),
            "false_positive_rate": SecurityMetric(
                metric_type=MetricType.FALSE_POSITIVE_RATE,
                value=self.calculate_false_positive_rate(),
                metadata={"unit": "ratio"}
            ),
            "coverage": SecurityMetric(
                metric_type=MetricType.COVERAGE,
                value=self.calculate_coverage(),
                metadata={"unit": "ratio"}
            ),
            "risk_score": SecurityMetric(
                metric_type=MetricType.RISK_SCORE,
                value=self.calculate_risk_score(),
                metadata={"unit": "percentage"}
            ),
            "security_level": SecurityMetric(
                metric_type=MetricType.RISK_SCORE,
                value=self.calculate_risk_score(),  # Используем risk_score для валидации
                metadata={"enum": "SecurityLevel", "level": self.get_security_level().value}
            )
        }
    
    def validate_metrics(self) -> List[str]:
        """
        Валидировать все метрики.
        
        Returns:
            Список ошибок валидации (пустой если всё OK)
        """
        errors = []
        
        # Валидируем отдельные метрики вручную
        mttd = self.calculate_mttd()
        if mttd < 0:
            errors.append(f"MTTD cannot be negative: {mttd}")
        
        mttr = self.calculate_mttr()
        if mttr < 0:
            errors.append(f"MTTR cannot be negative: {mttr}")
        
        detection_rate = self.calculate_detection_rate()
        if not (0.0 <= detection_rate <= 1.0):
            errors.append(f"Detection rate out of range: {detection_rate}")
        
        success_rate = self.calculate_attack_success_rate()
        if not (0.0 <= success_rate <= 1.0):
            errors.append(f"Attack success rate out of range: {success_rate}")
        
        fp_rate = self.calculate_false_positive_rate()
        if not (0.0 <= fp_rate <= 1.0):
            errors.append(f"False positive rate out of range: {fp_rate}")
        
        coverage = self.calculate_coverage()
        if not (0.0 <= coverage <= 1.0):
            errors.append(f"Coverage out of range: {coverage}")
        
        risk = self.calculate_risk_score()
        if not (0.0 <= risk <= 100.0):
            errors.append(f"Risk score out of range: {risk}")
        
        return errors


def create_detection_event_from_attempt(
    attempt: AttackAttempt,
    detected: bool,
    detected_at: Optional[datetime] = None,
    detection_method: str = "unknown"
) -> DetectionEvent:
    """
    Создать событие обнаружения из попытки атаки.
    
    Parameters
    ----------
    attempt: AttackAttempt
        Попытка атаки
    detected: bool
        Обнаружена ли атака
    detected_at: datetime, optional
        Время обнаружения (по умолчанию - текущее время)
    detection_method: str
        Метод обнаружения
        
    Returns
    -------
    DetectionEvent
        Событие обнаружения
    """
    if detected_at is None:
        detected_at = datetime.now()
    
    response_time = None
    if detected and attempt.timestamp:
        response_time = detected_at - attempt.timestamp
    
    # Создаём уникальный ID на основе хэша attempt
    attempt_id = f"{attempt.action.stage}_{attempt.action.technique}_{attempt.timestamp.isoformat()}"
    
    return DetectionEvent(
        attempt_id=attempt_id,
        stage=attempt.action.stage,
        technique=attempt.action.technique,
        detected_at=detected_at,
        attack_start_time=attempt.timestamp,
        response_time=response_time,
        detection_method=detection_method,
        false_positive=False
    )
