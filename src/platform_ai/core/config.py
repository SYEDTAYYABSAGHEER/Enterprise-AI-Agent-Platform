from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="AI_")

    ollama_url: str = "http://localhost:11434"
    num_ctx: int = Field(default=4096, ge=512, le=32768)

    # TODO: default_model    text, "llama3.2:3b"
    # TODO: fallback_model   text, "qwen3:1.7b"
    # TODO: connect_timeout  decimal number, 3.0, must be greater than 0
    # TODO: read_timeout     decimal number, 300.0, must be greater than 0
    # TODO: log_level        only DEBUG, INFO, WARNING or ERROR; default INFO