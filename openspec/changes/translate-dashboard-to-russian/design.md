## Context

The dashboard UI is currently only in English. Russian-speaking stakeholders need access to the dashboard in their native language. The dashboard consists of multiple visualization components that display simulation controls, metrics, and attack animations.

**Current State:**
- `src/visualization/components.py` contains control panel and metrics labels in English
- `src/visualization/dash_app.py` contains progress messages and button text in English
- `src/visualization/animator.py` contains animation titles and status text in English
- `src/visualization/graphs.py` contains Sankey diagram titles and labels in English

**Constraints:**
- Technical terms (MITRE stages, CVE IDs, hostnames) must remain in English
- Component IDs and callback references must not be changed
- Function/variable names must not be changed
- No changes to simulation logic or data flow

## Goals / Non-Goals

**Goals:**
- Translate all user-facing UI text labels to Russian
- Translate progress messages, button text, and error messages to Russian
- Translate visualization titles and graph labels to Russian
- Ensure all callbacks and functionality continue to work

**Non-Goals:**
- Translating code comments or documentation
- Translating file paths or configuration content
- Creating a multi-language switching mechanism
- Changing any technical terminology to Russian

## Decisions

**Translation Approach: Direct String Replacement**

Replace English UI strings with Russian equivalents directly in the source files. This is a straightforward localization approach suitable for a single target language.

**Keep Technical Terms in English**

Industry-standard terms like MITRE ATT&CK stages (RECONNAISSANCE, INITIAL_ACCESS, etc.), CVE identifiers, and hostnames remain in English to maintain technical accuracy and cross-language compatibility.

**Files Modified in Order:**
1. `src/visualization/components.py` - Main control panel and metrics labels
2. `src/visualization/graphs.py` - Sankey diagram titles and labels
3. `src/visualization/animator.py` - Animation titles and status text
4. `src/visualization/dash_app.py` - Messages and button text

## Risks / Trade-offs

- [Risk] Accidental translation of callback IDs → Mitigation: Use careful find/replace with exact string matching
- [Risk] Breaking Dash callbacks with incorrect string references → Mitigation: Verify all changes with syntax check before testing
- [Risk] Missing some UI strings → Mitigation: Manual verification of dashboard after implementation

## Translation Dictionary (Reference)

**Control Panel:**
| English | Russian |
|---------|---------|
| Simulation Controls | Элементы управления симуляцией |
| Network Configuration | Конфигурация сети |
| Attacker Profile | Профиль злоумышленника |
| Number of Runs | Количество запусков |
| Random Seed | Случайное начальное число |
| Human Factor | Человеческий фактор |
| RL Agent | Агент RL |
| Run Simulation | Запустить моделирование |
| Export Results | Экспортировать результаты |

**Metrics:**
| English | Russian |
|---------|---------|
| Simulation Metrics | Показатели моделирования |
| Mean Time To Compromise | Среднее время до компрометации |
| Attack Success Rate | Коэффициент успешности атаки |
| Detection Rate | Скорость обнаружения |
| Risk Score | Оценка риска |
| Critical Asset Exposure | Критический риск для активов |
| Attack Flow | Поток атак |
| Detection Layers | Уровни обнаружения |

**Messages:**
| English | Russian |
|---------|---------|
| ✓ Simulation complete | ✓ Моделирование завершено |
| Running... | Выполняется... |
| Exported! | Экспортировано! |
| Export Failed | Экпорт не удался |
| No attack path data available | Нет данных о пути атаки |
| No simulation results available | Нет результатов симуляции |

**Titles:**
| English | Russian |
|---------|---------|
| Cyber Attack Simulator Dashboard | Панель управления симулятором кибератак |
| Interactive simulation and visualization tool | Интерактивный инструмент для моделирования и визуализации |
| Network Topology | Топология сети |
| Attack Animation | Анимация атаки |
| Attack Progression Animation | Анимация прогресса атаки |
| Detection Layer Effectiveness | Эффективность уровней обнаружения |
| Top 15 Attack Transitions | Топ-15 переходов атаки |

**DO NOT TRANSLATE:**
- MITRE stages (RECONNAISSANCE, INITIAL_ACCESS, etc.)
- CVE IDs (CVE-2023-1234)
- Hostnames (fw-dmz, ws-user-01)
- Component IDs (id="run-simulation-button")
- Function/variable names
- File paths
