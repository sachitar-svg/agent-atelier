from __future__ import annotations

from src.config import settings


def web_search(query: str, max_results: int | None = None) -> str:
    """Return numbered web results as text. Never raises: failures become a note
    so the Researcher can label the brief as unverified instead of crashing."""
    max_results = max_results or settings.search_results
    try:
        from ddgs import DDGS

        hits = list(DDGS().text(query, max_results=max_results))
    except Exception as exc:  # network down, rate limit, package missing
        return f"(Web search unavailable: {exc}. No external sources could be retrieved.)"

    if not hits:
        return "(Web search returned no results.)"

    return "\n\n".join(
        f"[{i}] {h.get('title', 'Untitled')}\nURL: {h.get('href', '')}\n{h.get('body', '')}"
        for i, h in enumerate(hits, 1)
    )
