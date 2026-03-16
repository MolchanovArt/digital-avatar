from __future__ import annotations

from functools import lru_cache

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class MissingOpenAIAPIKeyError(RuntimeError):
    pass


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        populate_by_name=True,
    )

    openai_api_key: str | None = None
    openai_model: str = "gpt-5.4"
    openai_fast_model: str = "gpt-5-mini-2025-08-07"
    openai_embedding_model: str = "text-embedding-3-small"

    telegram_bot_token: str | None = None

    persona_agent_db_path: str = Field(
        default="memory/private/persona_agent.db",
        validation_alias=AliasChoices("PERSONA_AGENT_DB_PATH", "ART_AVATAR_DB_PATH"),
    )
    persona_agent_top_k: int = Field(
        default=8,
        validation_alias=AliasChoices("PERSONA_AGENT_TOP_K", "ART_AVATAR_TOP_K"),
    )
    persona_agent_max_recent_messages: int = Field(
        default=10,
        validation_alias=AliasChoices("PERSONA_AGENT_MAX_RECENT_MESSAGES", "ART_AVATAR_MAX_RECENT_MESSAGES"),
    )
    persona_agent_enable_memory_writes: bool = Field(
        default=True,
        validation_alias=AliasChoices(
            "PERSONA_AGENT_ENABLE_MEMORY_WRITES",
            "ART_AVATAR_ENABLE_MEMORY_WRITES",
        ),
    )
    persona_agent_owner_user_id: str | None = Field(
        default=None,
        validation_alias=AliasChoices("PERSONA_AGENT_OWNER_USER_ID", "ART_AVATAR_OWNER_USER_ID"),
    )

    persona_agent_profile_path: str | None = Field(
        default=None,
        validation_alias=AliasChoices("PERSONA_AGENT_PROFILE_PATH"),
    )
    persona_agent_facts_path: str | None = Field(
        default=None,
        validation_alias=AliasChoices("PERSONA_AGENT_FACTS_PATH"),
    )
    persona_agent_config_path: str | None = Field(
        default=None,
        validation_alias=AliasChoices("PERSONA_AGENT_CONFIG_PATH"),
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def missing_openai_api_key_message(command_hint: str = 'python -m persona_agent chat --message "Hello"') -> str:
    return "\n".join(
        [
            "OPENAI_API_KEY is not set.",
            "Add it to .env or export it in your shell, then rerun:",
            "  export OPENAI_API_KEY=...",
            f"  {command_hint}",
        ]
    )


def require_openai_api_key(
    settings: Settings,
    *,
    command_hint: str = 'python -m persona_agent chat --message "Hello"',
) -> str:
    if settings.openai_api_key:
        return settings.openai_api_key
    raise MissingOpenAIAPIKeyError(missing_openai_api_key_message(command_hint))
