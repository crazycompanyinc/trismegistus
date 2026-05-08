"""Web dashboard for HERMES."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from trismegistus.api.rest import create_app
from trismegistus.kernel import Kernel


def create_dashboard(kernel: Kernel | None = None) -> FastAPI:
    app = create_app(kernel)
    static_dir = Path(__file__).parent / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", response_class=HTMLResponse)
    async def index() -> str:
        return (Path(__file__).parent / "templates" / "index.html").read_text()

    return app
