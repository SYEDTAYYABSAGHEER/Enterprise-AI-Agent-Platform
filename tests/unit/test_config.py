import pytest
from pydantic import ValidationError

from platform_ai.core.config import Settings
from platform_ai.llm.context import estimate_messages, estimate_tokens


def test_defaults():
    settings = Settings(_env_file=None)
    assert settings.default_model == "llama3.2:3b"
    assert settings.num_ctx == 4096


def test_environment_overrides_default(monkeypatch):
    monkeypatch.setenv("AI_NUM_CTX", "8192")
    assert Settings(_env_file=None).num_ctx == 8192


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("AI_NUM_CTX", "100"),
        ("AI_NUM_CTX", "abc"),
        ("AI_READ_TIMEOUT", "0"),
        ("AI_LOG_LEVEL", "LOUD"),
    ],
)
def test_invalid_values_are_rejected(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)

def test_estimate_tokens():
    assert estimate_tokens("") == 1
    assert estimate_tokens("a" * 40) == 11


def test_estimate_messages():
    message = {"role": "user", "content": "a" * 40}
    assert estimate_messages([]) == 0
    assert estimate_messages([message, message, message]) == 33