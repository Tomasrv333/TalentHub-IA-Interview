"""Entry point — run with: uvicorn main:app --reload"""

import structlog

from aura_interviewer.api.app import create_app

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer() if True else structlog.processors.JSONRenderer(),
    ]
)

app = create_app()
