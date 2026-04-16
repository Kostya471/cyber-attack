## ADDED Requirements

### Requirement: InsiderThreatModel motivation types
Система SHALL поддерживать различные типы мотивации инсайдеров: financial, revenge, ideology, coercion.

#### Scenario: Financial motivation
- **WHEN** создается инсайдер с motivation_type = financial
- **THEN** финансовое давление учитывается при расчете вероятности атаки

#### Scenario: Revenge motivation
- **WHEN** создается инсайдер с motivation_type = revenge
- **THEN** уровень обиды (grievance_level) влияет на вероятность атаки

#### Scenario: Ideology motivation
- **WHEN** создается инсайдер с motivation_type = ideology
- **THEN** идеологические факторы учитываются в мотивации

#### Scenario: Coercion motivation
- **WHEN** создается инсайдер с motivation_type = coercion
- **THEN** внешнее давление учитывается в модели

### Requirement: Insider detection probability
Система SHALL рассчитывать вероятность обнаружения инсайдерской угрозы.

#### Scenario: Detection probability formula
- **WHEN** рассчитывается P_detect
- **THEN** используется формула: baseline_deviation*0.3 + data_volume*0.3 + time_anomaly*0.2 + dlp_trigger*0.2

#### Scenario: Insider vs external detection
- **WHEN** сравнивается обнаружение инсайдеров и внешних атакующих
- **THEN** insider_detection_rate < external_detection_rate

#### Scenario: Insider success rate
- **WHEN** сравнивается успешность инсайдеров и внешних атакующих
- **THEN** insider_success_rate > external_success_rate

### Requirement: Insider attack simulation
Система SHALL симулировать инсайдерские атаки с моделированием эксфильтрации данных и злоупотребления привилегиями.

#### Scenario: Privilege abuse detection
- **WHEN** симулируется атака инсайдера с privilege_abuse
- **THEN** возвращается privilege_abuse_detected = True для привилегированных пользователей

#### Scenario: Data exfiltration simulation
- **WHEN** моделируется эксфильтрация данных
- **THEN** учитывается объем данных и аномалии времени

#### Scenario: Insider attack generation
- **WHEN** вызывается generate_insider_attack(context)
- **THEN** возвращается InsiderAttack с типом мотивации и параметрами атаки
