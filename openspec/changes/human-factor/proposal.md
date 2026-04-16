## Why

Реализация моделирования человеческого фактора необходимо для повышения реалистичности симуляции кибератак. Согласно Verizon DBIR, более 90% взломов связаны с человеческим фактором - фишинг, инсайдерские угрозы и социальная инженерия являются главными векторами атак. Текущая Stage 2 не учитывает эти критически важные элементы, что ограничивает научную валидность и практическую применимость симулятора для оценки рисков.

## What Changes

### Новые возможности
- **UserPersonality модель** - dataclass с 10 чертами личности (Big Five + факторы безопасности)
- **HumanBehaviorSimulator** - симулятор состояния человека с учетом времени суток и контекста
- **PhishingModel** - модель фишинговых атак с многофакторным расчетом вероятности клика
- **InsiderThreatModel** - модель инсайдерских угроз с типами мотивации
- **Human Factor Metrics** - метрики для оценки эффективности фишинга и инсайдерских угроз
- **Pydantic V2 миграция** - обновление моделей для использования @field_validator

### Новые файлы
- `src/models/personality.py` - модель личности пользователя
- `src/human_factor/behavior.py` - симулятор человеческого поведения
- `src/human_factor/phishing.py` - модель фишинговых атак
- `src/human_factor/insider.py` - модель инсайдерских угроз
- `configs/human_factor/user_personalities.json` - профили личности
- `configs/scenarios/phishing_campaign.json` - сценарий фишинговой кампании
- `configs/scenarios/insider_threat.json` - сценарий инсайдерской угрозы
- `tests/test_human_factor.py` - тесты человеческого фактора (30+)
- `tests/test_pydantic_migration.py` - тесты миграции Pydantic V2

### Модифицируемые файлы
- `src/simulator/engine.py` - интеграция моделей человеческого фактора
- `src/metrics/security.py` - добавление метрик человеческого фактора
- `src/models/node.py` - Pydantic V2 миграция
- `src/models/network.py` - Pydantic V2 миграция
- `requirements.txt` - обновление версии pydantic

## Capabilities

### New Capabilities
- **user-personality**: Модель личности пользователя с 10 чертами (openness, conscientiousness, extraversion, agreeableness, neuroticism, security_awareness, risk_tolerance, click_tendency, curiosity, authority_compliance, peer_influence)
- **human-behavior**: Симулятор состояния человека с временными модификаторами (часы 9-11: alertness *= 1.2, пятница: compliance *= 0.8, понедельник: stress += 0.15)
- **phishing-model**: Модель фишинга с формулой P_click = email_score*0.35 + personality_score*0.25 + state_score*0.25 + context_score*0.15
- **insider-threat**: Модель инсайдерских угроз с типами мотивации (financial, revenge, ideology, coercion)
- **human-factor-metrics**: Метрики для расчета phishing_success_rate, insider_threat_metrics, human_detection_contribution

### Modified Capabilities
- **simulation-engine**: Расширение существующего движка симуляции для интеграции человеческого фактора
- **security-metrics**: Добавление новых метрик для оценки человеческого фактора

## Impact

### Затронутые компоненты
- **src/simulator/engine.py**: Интеграция HumanBehaviorSimulator, PhishingModel, InsiderThreatModel в цикл симуляции
- **src/metrics/security.py**: Добавление методов calculate_phishing_success_rate, calculate_insider_threat_metrics, calculate_human_detection_contribution
- **src/models/**: Pydantic V2 миграция для node.py и network.py

### Зависимости
- Требуется Pydantic >= 2.0.0 для использования @field_validator
- Существующие зависимости Stage 2 (AttackState, AttackAction, BetaDistribution, Network, Node, User)

### Производительность
- Целевой показатель: 100 симуляций Монте-Карло с человеческим фактором < 10 секунд
- Сохранение существующего бенчмарка Stage 2 (~2 секунды для базовых симуляций)
