import io
import json
import sys
import types
import urllib.error

import pytest
from crewai import Process

from src.crew_workflow import (
    build_crew,
    clean_markdown,
    looks_truncated,
    run_crew,
)
from src.errors import EmptyTopicError, ModelConnectionError
from src.llm import check_ollama
from src.research import web_search


def test_empty_topic_rejected():
    with pytest.raises(EmptyTopicError):
        run_crew("   ")


def test_none_topic_rejected():
    with pytest.raises(EmptyTopicError):
        run_crew(None)


def test_ollama_down(monkeypatch):
    def boom(*args, **kwargs):
        raise urllib.error.URLError("refused")

    monkeypatch.setattr("urllib.request.urlopen", boom)
    with pytest.raises(ModelConnectionError, match="Cannot reach Ollama"):
        check_ollama()


def test_model_not_installed(monkeypatch):
    body = json.dumps({"models": [{"name": "some-other-model:1b"}]}).encode()
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: io.BytesIO(body))
    with pytest.raises(ModelConnectionError, match="not installed"):
        check_ollama()


def test_search_failure_does_not_crash(monkeypatch):
    fake = types.ModuleType("ddgs")

    class Boom:
        def text(self, *args, **kwargs):
            raise RuntimeError("offline")

    fake.DDGS = Boom
    monkeypatch.setitem(sys.modules, "ddgs", fake)
    assert "unavailable" in web_search("anything")


def test_crew_structure():
    crew = build_crew()
    assert len(crew.agents) == 3
    assert len(crew.tasks) == 3
    assert crew.process == Process.sequential
    research, writing, review = crew.tasks
    assert writing.context == [research]
    assert review.context == [research, writing]  # reviewer sees both


def test_clean_markdown_strips_fence():
    assert clean_markdown("```markdown\n## Title\n\nBody.\n```") == "## Title\n\nBody."
    assert clean_markdown("## Plain") == "## Plain"


def test_truncation_detection():
    assert looks_truncated("...like scheduling, attendance")
    assert not looks_truncated("A complete sentence.")
    assert not looks_truncated("Text\n\n## Sources\n[1] x http://a")