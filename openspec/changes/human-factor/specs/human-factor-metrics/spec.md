## ADDED Requirements

### Requirement: Phishing success rate calculation
Система SHALL предоставлять метод расчета成功率 фишинговых атак.

#### Scenario: Calculate phishing success rate
- **WHEN** вызывается calculate_phishing_success_rate(results)
- **THEN** возвращается float значение в диапазоне [0.0, 1.0]

#### Scenario: Empty results handling
- **WHEN** results пустой
- **THEN** возвращается 0.0

#### Scenario: High awareness impact
- **WHEN** рассчитывается success rate для high awareness пользователей
- **THEN** результат ниже, чем для low awareness

### Requirement: Insider threat metrics
Система SHALL предоставлять методы расчета метрик инсайдерских угроз.

#### Scenario: Calculate insider threat metrics
- **WHEN** вызывается calculate_insider_threat_metrics(results)
- **THEN** возвращается словарь с: success_rate, detection_rate, avg_damage

#### Scenario: Insider vs external comparison
- **WHEN** сравниваются метрики инсайдеров и внешних атакующих
- **THEN** insider_success_rate > external_success_rate
- **AND** insider_detection_rate < external_detection_rate

### Requirement: Human detection contribution
Система SHALL рассчитывать вклад человеческого фактора в обнаружение атак.

#### Scenario: Calculate human detection contribution
- **WHEN** вызывается calculate_human_detection_contribution(results)
- **THEN** возвращается float > 0

#### Scenario: Zero trials handling
- **WHEN** количество trials равно 0
- **THEN** возвращается 0.0 без ошибки

### Requirement: Awareness impact calculation
Система SHALL оценивать влияние осведомленности пользователей на безопасность.

#### Scenario: Calculate awareness impact
- **WHEN** вызывается calculate_awareness_impact(results)
- **THEN** возвращается словарь с: high_awareness_rate, low_awareness_rate, improvement_factor

### Requirement: AdvancedSecurityMetrics integration
Система SHALL интегрировать новые метрики в существующий класс AdvancedSecurityMetrics.

#### Scenario: New methods available
- **WHEN** импортируется AdvancedSecurityMetrics
- **THEN** доступны все новые методы: calculate_phishing_success_rate, calculate_insider_threat_metrics, calculate_human_detection_contribution, calculate_awareness_impact
