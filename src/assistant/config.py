"""Configurações da aplicação, lidas do ambiente (.env)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # OpenAI
    openai_api_key: str = ""
    openai_chat_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    # Infra
    database_url: str = "postgresql://assistant:assistant@localhost:5433/assistant"
    redis_url: str = "redis://localhost:6380/0"

    # CORS
    allowed_origins: str = "http://localhost:5173"

    # Atendimento humano (operador)
    operator_token: str = ""  # vazio = endpoints de operador desabilitados
    # Usuários da intranet no formato "email:senha;email:senha". Login válido devolve o token.
    operator_users: str = ""
    notify_whatsapp: str = ""  # número avisado quando começa um chat (vazio = não avisa)

    @property
    def operator_user_map(self) -> dict[str, str]:
        mapa: dict[str, str] = {}
        for par in self.operator_users.split(";"):
            if ":" in par:
                email, senha = par.split(":", 1)
                if email.strip():
                    mapa[email.strip().lower()] = senha
        return mapa

    # Rate limit
    rate_limit_max: int = 20
    rate_limit_window_seconds: int = 60

    # WhatsApp (Evolution API)
    evolution_url: str = "http://localhost:8084"
    evolution_api_key: str = ""
    evolution_instance: str = "cognosbr"
    whatsapp_webhook_secret: str = ""

    # RabbitMQ (fila de mensagens do WhatsApp)
    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
