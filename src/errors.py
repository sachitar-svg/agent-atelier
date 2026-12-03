class ModelConnectionError(RuntimeError):
    """Ollama is unreachable or the configured model is not installed."""


class EmptyTopicError(ValueError):
    """The user did not supply a research topic."""
