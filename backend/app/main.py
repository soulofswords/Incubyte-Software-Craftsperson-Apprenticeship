"""Application factory: wires routers, exception handlers and configuration.

Run with: uvicorn app.main:create_app --factory
"""

import os

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.database import create_session_factory
from app.errors import DomainError
from app.routers import auth, bookings, events


def create_app(database_url: str | None = None, jwt_secret: str | None = None) -> FastAPI:
    app = FastAPI(title="Event Ticket Booking API")
    app.state.session_factory = create_session_factory(
        database_url or os.getenv("DATABASE_URL", "sqlite:///data/tickets.db")
    )
    app.state.jwt_secret = jwt_secret or os.getenv("JWT_SECRET", "dev-only-change-me")

    @app.exception_handler(DomainError)
    async def handle_domain_error(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)
    return app
