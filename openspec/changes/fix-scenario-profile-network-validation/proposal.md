## Why

При запуске симуляции с конфигами `phishing_campaign` и `insider_threat` возникает ошибка валидации Pydantic `Field required [type=missing]` для поля `nodes` в модели `Network`. Эти конфиги являются профилями сценариев (содержат `email_templates`, `motivation_types` и т.д.) и **не содержат** сетевую топологию (`nodes`/`edges`). 

При этом демо-конфиги (`phishing_demo.json`) и сетевые конфиги (`techno_stroy_full.json`) работают корректно, так как содержат либо вложенный объект `network`, либо поля `nodes`/`edges` в корне.

**Корневая причина**: В [`dash_app.py:490`](src/visualization/dash_app.py:490) код `Network(**network_data)` предполагает, что `network_data` всегда содержит `nodes` и `edges`. Фоллбэк `config.get("network", config)` не решает проблему для сценариев без сетевой топологии.

## What Changes

1. **Модификация модели `Network`** ([`src/models/network.py`](src/models/network.py:22)):
   - Сделать поля `nodes` и `edges` опциональными с пустыми списками по умолчанию
   
2. **Добавление валидации в `SimulationEngine`** ([`src/simulator/engine.py`](src/simulator/engine.py)):
   - Если `nodes` пуст или отсутствует — использовать default network topology
   - Или выбрасывать понятную ошибку с инструкцией

3. **Обработка ошибки `_reload-hash` (Dash reloader)**:
   - Добавить delay или retry логику при инициализации Reloader
   - Или отключить reloader для production режима

## Capabilities

### New Capabilities

- `scenario-network-resolution`: Механизм определения и загрузки сетевой топологии для сценариев. Когда сценарий не содержит `nodes`/`edges`, система должна:
  1. Проверить наличие `default_network` или `network` ссылки в сценарии
  2. Загрузить дефолтную сеть из `configs/network/`
  3. Выбросить понятную ошибку если сеть не найдена

### Modified Capabilities

- `network-model`: Модель `Network` требует изменения — поля `nodes` и `edges` становятся опциональными

## Impact

** затронутые файлы:**
- `src/models/network.py` — изменение модели
- `src/visualization/dash_app.py` — логика загрузки конфигов
- `src/simulator/engine.py` — валидация при создании движка

**Нет Breaking Changes** для существующих рабочих конфигов:
- `techno_stroy_full.json` — продолжит работать (содержит `nodes`/`edges`)
- Демо-конфиги — продолжат работать (содержат вложенный `network`)
