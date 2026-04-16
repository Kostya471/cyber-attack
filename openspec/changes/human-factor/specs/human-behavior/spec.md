## ADDED Requirements

### Requirement: HumanBehaviorSimulator state management
Система SHALL предоставлять симулятор состояния человека, который обновляет состояние на основе времени суток, дня недели и контекста.

#### Scenario: Morning alertness boost
- **WHEN** текущий час в диапазоне 9-11
- **THEN** alertness умножается на 1.2

#### Scenario: Afternoon fatigue
- **WHEN** текущий час в диапазоне 14-16
- **THEN** alertness умножается на 0.8 и fatigue увеличивается на 0.2

#### Scenario: End of day compliance drop
- **WHEN** текущий час >= 17
- **THEN** compliance умножается на 0.7 и stress увеличивается на 0.1

#### Scenario: Monday stress increase
- **WHEN** день недели = 0 (понедельник)
- **THEN** stress увеличивается на 0.15 и alertness умножается на 0.9

#### Scenario: Friday alertness reduction
- **WHEN** день недели = 4 (пятница)
- **THEN** alertness умножается на 0.85 и compliance умножается на 0.8

### Requirement: Context-based state modifiers
Система SHALL применять модификаторы состояния на основе контекста симуляции.

#### Scenario: Recent incident alert
- **WHEN** в контексте есть recent_incident = true
- **THEN** alertness умножается на 1.3

#### Scenario: Deadline pressure
- **WHEN** в контексте есть deadline_pressure = true
- **THEN** stress увеличивается на 0.2 и compliance умножается на 0.6

### Requirement: HumanState output
Система SHALL возвращать объект HumanState с вычисленными значениями alertness, fatigue, stress, compliance.

#### Scenario: State calculation
- **WHEN** вызывается update_state(context)
- **THEN** возвращается HumanState с вычисленными модификаторами

#### Scenario: State clamping
- **WHEN** вычисленные значения выходят за пределы [0.0, 1.0]
- **THEN** значения ограничиваются диапазоном [0.0, 1.0]
