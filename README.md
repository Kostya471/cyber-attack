# Cyber Attack Simulator

**Version:** 2.0  
**Last Updated:** 2026-03-23  
**Test Status:** 263 tests total, 258 passing (98.1%)

Симулятор кибер-атак с интерактивным dashboard для визуализации и анализа сценариев.

## Возможности

- **Интерактивный Dashboard**: Визуализация атак в реальном времени
- **Monte Carlo симуляции**: Статистический анализ сценариев
- **CLI интерфейс**: Командная строка для автоматизации
- **Human Factor моделирование**: Реалистичное поведение пользователей
- **RL Agent интеграция**: Поддержка агентов на основе обучения с подкреплением

## Установка

```bash
pip install -r requirements.txt
```

## Быстрый старт

### Запуск Dashboard

```bash
python src/main.py dashboard
# или с параметрами
python src/main.py dashboard --port 8050 --debug
```

Откройте `http://127.0.0.1:8050` в браузере.

### Запуск Demo сценариев

```bash
# Фишинг атака
python src/main.py demo -s phishing

# APT сценарий
python src/main.py demo -s apt

# Внутренняя угроза
python src/main.py demo -s insider

# Ransomware
python src/main.py demo -s ransomware
```

## Dashboard Usage

### Control Panel (Левая панель)

| Параметр | Описание | Диапазон |
|----------|----------|----------|
| Network Config | Топология сети | techno_stroy_full |
| Attacker Profile | Профиль атакующего | novice/expert/apt/insider |
| Number of Runs | Количество симуляций | 10-1000 |
| Random Seed | Seed для воспроизводимости | integer |
| Human Factor | Моделирование человеческого фактора | on/off |
| RL Agent | Использовать RL агента | on/off |

### Metrics Display (Правая панель)

- **MTTC**: Mean Time To Compromise - среднее время до компрометации
- **ASR**: Attack Success Rate - процент успешных атак
- **Detection Rate**: Частота обнаружения атак
- **Risk Score**: Оценка риска (0-10)
- **Critical Asset Exposure**: Количество скомпрометированных критических активов

### Визуализации

- **Network Graph**: Интерактивный граф сети с zoom/pan
- **Attack Flow Sankey**: Диаграмма потока по MITRE ATT&CK стадиям
- **Detection Layer Sankey**: Анализ эффективности обнаружения

## CLI Commands

### run

Запуск симуляции:
```bash
python src/main.py run \
  --config configs/network/techno_stroy_full.json \
  --attacker configs/attackers/apt.json \
  --n-runs 100 \
  --seed 42
```

### dashboard

Интерактивный dashboard:
```bash
python src/main.py dashboard --port 8050 --debug
```

### animate

Генерация анимации атаки:
```bash
python src/main.py animate --input results/simulation_results.json --output attack_animation.html
```

### demo

Запуск демо сценария:
```bash
python src/main.py demo -s phishing
```

### export

Экспорт результатов:
```bash
python src/main.py export --input results/simulation_results.json --format csv
```

## Структура проекта

```
.
├── configs/              # Конфигурационные файлы
│   ├── attackers/        # Профили атакующих
│   ├── network/          # Топологии сетей
│   └── scenarios/        # Сценарии симуляций
├── docs/                 # Документация
├── models/               # ML модели
├── results/              # Результаты симуляций
├── src/
│   ├── human_factor/     # Модели человеческого фактора
│   ├── metrics/          # Метрики безопасности
│   ├── ml/               # ML компоненты
│   ├── simulator/        # Движок симуляции
│   └── visualization/   # Визуализации (Dash, Plotly)
└── tests/                # Тесты
```

## Тестирование

```bash
# Запуск всех тестов
python -m pytest tests/ -v

# Тесты конкретного модуля
python -m pytest tests/test_engine.py -v
```

## Лицензия

MIT
