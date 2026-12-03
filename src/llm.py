from __future__ import annotations

import json
import urllib.error
import urllib.request

from crewai import LLM

from src.config import settings
from src.errors import ModelConnectionError


def check_ollama() -> None:
    """Fail fast with a readable message if Ollama or the model is unavailable."""
    url = f"{settings.base_url}/api/tags"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            installed = [m["name"] for m in json.load(resp).get("models", [])]
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise ModelConnectionError(
            f"Cannot reach Ollama at {settings.base_url}. "
            f"Start it with `ollama serve`. ({exc})"
        ) from exc

    wanted = settings.model
    if not any(n == wanted or n.split(":")[0] == wanted for n in installed):
        raise ModelConnectionError(
            f"Model `{wanted}` is not installed. Run `ollama pull {wanted}`."
        )


def crewai_llm() -> LLM:
    return LLM(
        model=f"ollama/{settings.model}",
        base_url=settings.base_url,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
    )
