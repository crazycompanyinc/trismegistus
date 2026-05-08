# HERMES API

Run the server:

```bash
hermes serve --port 8000
```

Core routes:

- `GET /agents`
- `POST /agents`
- `GET /agents/{id}`
- `POST /agents/{id}/start`
- `POST /agents/{id}/stop`
- `POST /agents/{id}/checkpoint`
- `POST /agents/{id}/restore`
- `GET /system/status`
- `GET /system/health`
- `POST /messages`
- `GET /messages/{agent_id}`
- `GET /chronicle/narrative`
- `WS /ws/events`
- `WS /ws/radar`
