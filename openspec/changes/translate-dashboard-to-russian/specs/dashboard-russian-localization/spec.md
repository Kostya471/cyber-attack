## ADDED Requirements

### Requirement: Dashboard UI text in Russian

The dashboard SHALL display all user-facing UI text in Russian language.

#### Scenario: Control panel labels translated
- **WHEN** user views the dashboard control panel
- **THEN** all labels shall appear in Russian including: "Элементы управления симуляцией", "Конфигурация сети", "Профиль злоумышленника", "Количество запусков", "Случайное начальное число", "Человеческий фактор", "Агент RL", "Запустить моделирование", "Экспортировать результаты"

#### Scenario: Metrics panel labels translated
- **WHEN** user views the simulation metrics panel
- **THEN** all labels shall appear in Russian including: "Показатели моделирования", "Среднее время до компрометации", "Коэффициент успешности атаки", "Скорость обнаружения", "Оценка риска", "Критический риск для активов", "Поток атак", "Уровни обнаружения"

#### Scenario: Status messages translated
- **WHEN** simulation runs or completes
- **THEN** status messages shall appear in Russian including: "✓ Моделирование завершено", "Выполняется...", "Экспортировано!", "Экспорт не удался"

#### Scenario: Dashboard titles translated
- **WHEN** user views the main dashboard
- **THEN** titles shall appear in Russian including: "Панель управления симулятором кибератак", "Интерактивный инструмент для моделирования и визуализации"

#### Scenario: Graph titles translated
- **WHEN** user views Sankey diagrams and visualizations
- **THEN** titles shall appear in Russian including: "Топология сети", "Анимация атаки", "Анимация прогресса атаки", "Эффективность уровней обнаружения", "Топ-15 переходов атаки"

### Requirement: Technical terms remain in English

The dashboard SHALL keep all technical terminology in English regardless of UI language.

#### Scenario: MITRE stages remain in English
- **WHEN** attack stages are displayed
- **THEN** MITRE ATT&CK framework stage names shall remain in English (RECONNAISSANCE, INITIAL_ACCESS, EXECUTION, PERSISTENCE, PRIVILEGE_ESCALATION, DEFENSE_EVASION, CREDENTIAL_ACCESS, DISCOVERY, LATERAL_MOVEMENT, COLLECTION, EXFILTRATION, IMPACT)

#### Scenario: CVE identifiers remain in English
- **WHEN** vulnerability references are displayed
- **THEN** CVE identifiers shall remain in their international format (e.g., CVE-2023-1234)

#### Scenario: Hostnames remain in English
- **WHEN** network hostnames are displayed
- **THEN** hostnames shall remain in English (e.g., fw-dmz, ws-user-01, srv-file-01)

#### Scenario: Component IDs remain unchanged
- **WHEN** Dash callback references are used
- **THEN** HTML element IDs shall remain in English to ensure callbacks function correctly (e.g., id="run-simulation-button")

### Requirement: Dashboard functionality preserved

The dashboard SHALL maintain all existing functionality after translation.

#### Scenario: All callbacks remain functional
- **WHEN** buttons and controls are clicked
- **THEN** all Dash callbacks shall continue to work correctly

#### Scenario: Simulation runs without errors
- **WHEN** simulation is executed via the Russian-labeled interface
- **THEN** simulation shall complete successfully with correct results

#### Scenario: No syntax errors in modified files
- **WHEN** Python syntax is validated
- **THEN** all modified files shall pass syntax validation
