from __future__ import annotations

import re
from dataclasses import dataclass

from crewai import Agent, Crew, Process, Task

from src.errors import EmptyTopicError
from src.llm import check_ollama, crewai_llm
from src.research import web_search


@dataclass
class CrewResult:
    brief: str
    draft: str
    final: str
    truncated: bool = False


def clean_markdown(text: str) -> str:
    """Remove a wrapping ```markdown fence that models often add."""
    text = (text or "").strip()
    m = re.match(r"^```(?:markdown|md)?\s*\n(.*?)\n?```$", text, re.DOTALL | re.IGNORECASE)
    return (m.group(1) if m else text).strip()


def looks_truncated(text: str) -> bool:
    """Heuristic: a finished report ends with sentence punctuation, a list/link
    or a Sources section, not mid-sentence."""
    t = (text or "").rstrip()
    return bool(t) and t[-1] not in ".!?)]*_`\"'\u201d" and "source" not in t.lower()[-600:]


def build_crew() -> Crew:
    llm = crewai_llm()

    researcher = Agent(
        role="Evidence Researcher",
        goal="Produce an accurate, source-aware evidence brief about: {topic}",
        backstory=(
            "You separate evidence from assumptions, cite sources by number, "
            "and clearly label anything that is uncertain."
        ),
        llm=llm, verbose=False, allow_delegation=False, max_iter=3,
    )
    writer = Agent(
        role="Technical Writer",
        goal="Turn the evidence brief into a structured, readable report without inventing facts.",
        backstory="You explain complex ideas clearly and preserve source attribution.",
        llm=llm, verbose=False, allow_delegation=False, max_iter=3,
    )
    reviewer = Agent(
        role="Critical Reviewer",
        goal="Check clarity, completeness, evidence usage and unsupported claims, then return a refined report.",
        backstory="You are demanding but constructive; you remove or flag claims the evidence does not support.",
        llm=llm, verbose=False, allow_delegation=False, max_iter=3,
    )

    research_task = Task(
        description=(
            "Prepare an evidence brief on: {topic}\n\n"
            "Web search results (use these as your evidence base):\n{sources}\n\n"
            "Identify key concepts, competing views, risks and practical examples. "
            "Cite sources as [1], [2]... and include their URLs. Mark any claim "
            "not backed by the sources as 'NEEDS VERIFICATION'."
        ),
        expected_output="A structured evidence brief: key findings, source list with URLs, and uncertainty labels.",
        agent=researcher,
    )
    writing_task = Task(
        description=(
            "Using only the evidence brief, write a structured Markdown report on {topic} "
            "of about 400-600 words. Use this exact structure, each heading ONCE: "
            "Introduction, Key Concepts, Applications, Benefits, Challenges and Risks, "
            "Conclusion, Sources. Finish with the Sources section listing the numbered "
            "sources and URLs from the brief. Do not add facts that are absent from the brief."
        ),
        expected_output="A well-structured Markdown report grounded in the evidence brief.",
        agent=writer,
        context=[research_task],
    )
    review_task = Task(
        description=(
            "Review the draft report against the evidence brief. Assess clarity, completeness, "
            "evidence usage and unsupported claims. Fix every problem you find and return ONLY "
            "the final refined Markdown report: no commentary, no code fences, no repeated "
            "headings, keep it under 600 words, and keep the numbered Sources section at the end. "
            "Only cite numbers that appear in the Sources list, list each URL once "
            "(merge duplicates and renumber), and remove any claim a cited source does not support."
        ),
        expected_output="A publication-ready, reviewed Markdown report.",
        agent=reviewer,
        context=[research_task, writing_task],  # Reviewer sees both earlier outputs
    )

    return Crew(
        agents=[researcher, writer, reviewer],
        tasks=[research_task, writing_task, review_task],
        process=Process.sequential,
        verbose=False,
    )


def run_crew(topic: str) -> CrewResult:
    topic = (topic or "").strip()
    if not topic:
        raise EmptyTopicError("Please enter a research topic.")

    check_ollama()  # raises ModelConnectionError with a helpful message

    sources = web_search(topic)
    result = build_crew().kickoff(inputs={"topic": topic, "sources": sources})

    outputs = [t.raw for t in result.tasks_output]
    outputs += [""] * (3 - len(outputs))
    final = clean_markdown(str(result))
    return CrewResult(
        brief=clean_markdown(outputs[0]),
        draft=clean_markdown(outputs[1]),
        final=final,
        truncated=looks_truncated(final),
    )