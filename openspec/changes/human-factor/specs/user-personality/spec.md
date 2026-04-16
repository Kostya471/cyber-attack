## ADDED Requirements

### Requirement: UserPersonality model with 10 traits
Система SHALL предоставлять модель личности пользователя с 10 чертами: openness, conscientiousness, extraversion, agreeableness, neuroticism, security_awareness, risk_tolerance, click_tendency, curiosity, authority_compliance.

#### Scenario: Default personality creation
- **WHEN** создается UserPersonality без параметров
- **THEN** все черты инициализируются значениями по умолчанию 0.5

#### Scenario: Custom personality creation
- **WHEN** создается UserPersonality с явными значениями черт
- **THEN** все значения валидируются и устанавливаются согласно входным данным

#### Scenario: Trait validation
- **WHEN** значение черты выходит за пределы [0.0, 1.0]
- **THEN** вызывается ValueError с описанием ошибки

### Requirement: Personality profile factory
Система SHALL предоставлять фабрику для создания типовых профилей личности из JSON конфигурации.

#### Scenario: Load personality from config
- **WHEN** загружается профиль личности из JSON файла
- **THEN** создается UserPersonality с соответствующими значениями

#### Scenario: Invalid config values
- **WHEN** JSON содержит значения вне диапазона [0.0, 1.0]
- **THEN** валидация завершается с ошибкой

### Requirement: Personality serialization
Система SHALL поддерживать сериализацию и десериализацию UserPersonality в/из JSON.

#### Scenario: Serialize personality to JSON
- **WHEN** вызывается метод сериализации
- **THEN** возвращается JSON представление со всеми 10 чертами

#### Scenario: Deserialize personality from JSON
- **WHEN** десериализуется JSON с полными данными
- **THEN** создается корректный объект UserPersonality
