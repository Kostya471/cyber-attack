Исправь валидацию Network в проекте cyber-attack-simulator так, чтобы сценарийные 
профили (phishing_campaign.json, insider_threat.json) работали без встроенной 
топологии сети.

ПРОБЛЕМА:
- dash_app.py:468 делает network_data = config.get("network", config)
- Если ключа "network" нет, fallback на весь config
- phishing_campaign.json и insider_threat.json не содержат ключ "network" и поля nodes/edges
- При попытке Network(**network_data) валидация Pydantic выдает: 
  "Field required [type=missing, input_value={'name': 'phishing...
"
- techno_stroy_full.json и phishing_demo.json работают потому что содержат nodes/edges

РЕШЕНИЕ:
1. В src/models/network.py сделай поля nodes и edges опциональными с пустыми 
   списками по умолчанию:
   nodes: List[Node] = []
   edges: List[Edge] = []

2. В src/visualization/dash_app.py измени логику получения network_data:
   - Если есть ключ "network" - используй его
   - Если ключа нет и в корне config есть nodes/edges - используем корень config
   - Если ничего нет - показывай понятную ошибку пользователю, что нужен 
     network config или добавь "network" в scenario profile

3. Опционально: добавь в scenario профили (phishing_campaign.json, 
   insider_threat.json) поле "default_network": true если они должны 
   подтягивать дефолтную сеть, или добавь "network_ref": "path/to/network.json" 
   для ссылки на внешний файл сети

НЕ ЛОМАЙ: techno_stroy_full.json, phishing_demo.json, и другие demo конфиги 
должны работать как раньше.

КОНФИГИ ТРЕБУЮЩИЕ ИСПРАВЛЕНИЯ:
1. configs/scenarios/phishing_campaign.json - добавить "default_network": true
2. configs/scenarios/insider_threat.json - добавить "default_network": true

Все эти конфиги уже учтены в change fix-scenario-profile-network-validation:
- tasks.md задачи 1.1-1.2, 5.1-5.2 покрывают исправление Network model и добавление default_network в конфиги
- tasks.md задачи 4.1-4.2 покрывают исправление dash_app.py
- tasks.md задачи 7.1-7.3 покрывают исправление ошибки _reload-hash

ЗАПУСК: /opsx:apply fix-scenario-profile-network-validation
