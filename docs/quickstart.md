# HERMES Quickstart

```bash
pip install -e .[test]
hermes init
hermes agent create developer --config examples/simple-agent.yaml
hermes agent start developer
hermes status
hermes demo
pytest
```

The dashboard is available from the same FastAPI application:

```bash
python -m uvicorn hermes.dashboard.app:create_dashboard --factory --reload
```
