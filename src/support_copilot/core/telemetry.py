from __future__ import annotations

import logging

from fastapi import FastAPI
from opentelemetry import trace

from support_copilot.core.config import Settings

logger = logging.getLogger(__name__)


def instrument_application(app: FastAPI, settings: Settings) -> None:
    if not settings.enable_tracing:
        return
    tracer = trace.get_tracer(__name__)
    app.state.tracer = tracer
    logger.info("Tracing enabled for application.")
