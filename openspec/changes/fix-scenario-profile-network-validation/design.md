## Context

**Текущее состояние:**

При загрузке конфигов в `dash_app.py:490` происходит:
```python
network_data = config.get("network", config)  # фоллбэк на весь config
network = Network(**network_data)              # Pydantic требует nodes/edges
```

Проблема в том, что `phishing_campaign.json` и `insider_threat.json` — это **сценарии-про