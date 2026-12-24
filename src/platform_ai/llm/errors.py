class LLMError(Exception):
    """Base class for every model failure."""


class LLMUnavailable(LLMError):
    """Ollama cannot be reached or failed internally."""


class ModelNotFound(LLMError):
    """The requested model is not installed."""


class LLMTimeout(LLMError):
    """The model took too long to answer."""