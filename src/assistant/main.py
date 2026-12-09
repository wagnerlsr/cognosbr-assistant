"""Aplicação FastAPI do Assistente CognosBR."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from assistant.api.chat import router as chat_router
from assistant.api.operator import router as operator_router
from assistant.api.whatsapp import router as whatsapp_router
from assistant.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    # Sem docs automáticas (Swagger/ReDoc/OpenAPI): é uma API interna do chat,
    # não precisa expor a estrutura publicamente.
    app = FastAPI(
        title="Assistente CognosBR",
        version="0.1.0",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origins,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    app.include_router(chat_router)
    app.include_router(operator_router)
    app.include_router(whatsapp_router)

    @app.get("/")
    def root() -> dict[str, str]:
        return {"service": "Assistente CognosBR", "site": "https://cognosbr.com.br"}

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
