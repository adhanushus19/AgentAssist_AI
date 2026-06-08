from __future__ import annotations

from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from support_copilot.api.deps import get_service
from support_copilot.api.routes import router
from support_copilot.core.config import get_settings
from support_copilot.core.logging import configure_logging
from support_copilot.core.telemetry import instrument_application
from support_copilot.observability.metrics import MetricsMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    service = getattr(app.state, "service", None) or get_service()
    await service.initialize()
    app.state.service = service
    yield


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        debug=settings.debug,
        lifespan=lifespan,
    )
    app.add_middleware(MetricsMiddleware)
    app.include_router(router, prefix=settings.api_prefix)
    instrument_application(app, settings)
    return app


app = create_app()


def run() -> None:  # pragma: no cover
    uvicorn.run("support_copilot.main:app", host="0.0.0.0", port=8000, reload=False)
