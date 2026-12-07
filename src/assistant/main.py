"""Aplicação FastAPI do Assistente CognosBR."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from assistant.api.chat import router as chat_router
from assistant.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Assistente CognosBR", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origins,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    app.include_router(chat_router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
