from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="AI_")

    ollama_url: str = "http://localhost:11434"
    default_model: str = "llama3.2:3b"
    fallback_model: str = "qwen3:1.7b"
    reply_tokens: int = Field(default=512, ge=64)
    num_ctx: int = Field(default=4096, ge=512, le=32768)
    connect_timeout: float = Field(default=3.0, gt=0)
    read_timeout: float = Field(default=300.0, gt=0)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
