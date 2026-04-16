## 1. Подготовка окружения

- [x] 1.1 Проверить существующие компоненты Stage 2 (engine.py, attack_state.py, stages.py, beta_distribution.py)
- [x] 1.2 Обновить requirements.txt: pydantic>=2.0.0
- [x] 1.3 Создать директорию src/human_factor/

## 2. Реализация модели личности

- [x] 2.1 Создать src/models/personality.py с dataclass UserPersonality
- [x] 2.2 Реализовать 10 черт личности: openness, conscientiousness, extraversion, agreeableness, neuroticism, security_awareness, risk_tolerance, click_tendency, curiosity, authority_compliance
- [x] 2.3 Добавить валидацию диапазона [0.0, 1.0] для всех черт
- [x] 2.4 Реализовать методы сериализации/десериализации

## 3. Реализация симулятора поведения человека

- [x] 3.1 Создать src/human_factor/behavior.py
- [x] 3.2 Реализовать класс HumanBehaviorSimulator
- [x] 3.3 Реализовать временные модификаторы (9-11: alertness*=1.2, 14-16: alertness*=0.8, 17+: compliance*=0.7)
- [x] 3.4 Реализовать дневные модификаторы (понедельник: stress+=0.15, пятница: compliance*=0.8)
- [x] 3.5 Реализовать контекстные модификаторы (recent_incident, deadline_pressure)
- [x] 3.6 Добавить clamping значений к [0.0, 1.0]

## 4. Реализация модели фишинга

- [x] 4.1 Создать src/human_factor/phishing.py
- [x] 4.2 Реализовать класс PhishingModel
- [x] 4.3 Реализовать расчет email_score (sophisticated*0.4 + sender_credibility*0.3 + urgency*0.2 + relevance*0.1)
- [x] 4.4 Реализовать расчет personality_score (curiosity*0.3 + (1-awareness)*0.3 + authority*urgency*0.2 + openness*0.2)
- [x] 4.5 Реализовать расчет state_score ((1-alertness)*0.4 + fatigue*0.3 + stress*0.3)
- [x] 4.6 Реализовать расчет context_score (deadline_pressure*0.2 + (hour>16)*0.1)
- [x] 4.7 Реализовать финальную формулу P_click = email_score*0.35 + personality_score*0.25 + state_score*0.25 + context_score*0.15
- [x] 4.8 Добавить clamping P_click к [0.05, 0.95]
- [x] 4.9 Интегрировать BetaDistribution для Монте-Карло симуляций

## 5. Реализация модели инсайдерских угроз

- [x] 5.1 Создать src/human_factor/insider.py
- [x] 5.2 Реализовать класс InsiderThreatModel
- [x] 5.3 Реализовать типы мотивации: financial, revenge, ideology, coercion
- [x] 5.4 Реализовать расчет вероятности обнаружения: P_detect = baseline_deviation*0.3 + data_volume*0.3 + time_anomaly*0.2 + dlp_trigger*0.2
- [x] 5.5 Реализовать симуляцию эксфильтрации данных
- [x] 5.6 Реализовать симуляцию злоупотребления привилегиями

## 6. Интеграция в SimulationEngine

- [x] 6.1 Обновить src/simulator/engine.py
- [x] 6.2 Добавить хук для фишинга на этапе initial_access
- [x] 6.3 Добавить хук для инсайдера на этапе privilege_escalation
- [x] 6.4 Интегрировать HumanBehaviorSimulator в цикл симуляции

## 7. Расширение метрик безопасности

- [x] 7.1 Обновить src/metrics/security.py
- [x] 7.2 Добавить метод calculate_phishing_success_rate(results)
- [x] 7.3 Добавить метод calculate_insider_threat_metrics(results)
- [x] 7.4 Добавить метод calculate_human_detection_contribution(results)
- [x] 7.5 Добавить метод calculate_awareness_impact(results)
- [x] 7.6 Обработать edge cases (пустые результаты, zero trials)

## 8. Pydantic V2 миграция

- [x] 8.1 Мигрировать src/models/node.py: заменить @validator на @field_validator
- [x] 8.2 Мигрировать src/models/network.py: заменить @validator на @field_validator
- [x] 8.3 Заменить class Config на model_config = ConfigDict()
- [x] 8.4 Проверить отсутствие deprecation warnings

## 9. Создание конфигурационных файлов

- [x] 9.1 Создать configs/human_factor/user_personalities.json
- [x] 9.2 Создать configs/scenarios/phishing_campaign.json
- [x] 9.3 Создать configs/scenarios/insider_threat.json
- [x] 9.4 Валидировать JSON структуры

## 10. Создание тестов

- [x] 10.1 Создать tests/test_human_factor.py (30+ тестов)
- [x] 10.2 Тесты для UserPersonality
- [x] 10.3 Тесты для HumanBehaviorSimulator
- [x] 10.4 Тесты для PhishingModel
- [x] 10.5 Тесты для InsiderThreatModel
- [x] 10.6 Тесты валидационных правил (phishing_success_high_awareness < phishing_success_low_awareness)
- [x] 10.7 Создать tests/test_pydantic_migration.py (5+ тестов)
- [x] 10.8 Запустить все тесты и убедиться в прохождении

## 11. Производительность и документация

- [x] 11.1 Провести бенчмарк: 100 симуляций должны выполняться < 10 секунд (2.56s - PASS)
- [x] 11.2 Добавить Google-style docstrings ко всем классам и публичным методам (уже добавлены)
- [x] 11.3 Добавить type hints на все параметры и возвращаемые значения (уже добавлены)
- [x] 11.4 Проверить финальный статус: openspec status --change "human-factor" (isComplete: true)
