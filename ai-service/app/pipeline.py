"""The three-step match pipeline: EXTRACT (LLM) -> SCORE (code) -> EXPLAIN (LLM).

    Resume ─► extract_profile ─┐
                               ├─► score() ─► explain() ─► AnalyzeResponse
    Job    ─► extract_job ─────┘
"""

import html
import json
import re
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path

from .llm import ChatClient, chat_json
from .schemas import (
    AnalyzeResponse,
    Explanation,
    Job,
    JobExtraction,
    MatchFacts,
    Profile,
    ProfileExtraction,
)
from .scoring import score
from .skills import dedupe

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
MAX_INPUT_CHARS = 12_000  # keeps small local models inside their context window


@lru_cache
def load_prompt(name: str) -> str:
    """Prompts live in files so you can tweak and compare them without touching code."""
    return (PROMPTS_DIR / f"{name}.txt").read_text(encoding="utf-8")


class _TextOnly(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in {"br", "p", "li", "div", "h1", "h2", "h3", "h4", "tr"}:
            self.parts.append("\n")


def strip_html(text: str) -> str:
    """Job APIs (Remotive, Himalayas) send descriptions as HTML. The LLM only needs text."""
    parser = _TextOnly()
    parser.feed(text)
    plain = html.unescape("".join(parser.parts)).replace("\xa0", " ")  # &nbsp; -> space
    plain = re.sub(r"[ \t]+", " ", plain)
    return re.sub(r"\n\s*\n+", "\n\n", plain).strip()


def extract_profile(client: ChatClient, profile: Profile) -> ProfileExtraction:
    text = (
        f"About me:\n{profile.about}\n\n"
        f"Skills I listed: {', '.join(profile.skills) or 'none'}\n\n"
        f"Resume:\n{profile.resume_text}"
    )[:MAX_INPUT_CHARS]
    result = chat_json(client, load_prompt("extract_profile"), text, ProfileExtraction)
    # Skills the user typed themselves always count, even if the LLM skipped them.
    result.skills = dedupe(profile.skills + result.skills)
    return result


def extract_job(client: ChatClient, job: Job) -> JobExtraction:
    text = (
        f"Title: {job.title}\nCompany: {job.company}\nLocation: {job.location}\n"
        f"Tags: {', '.join(job.skills) or 'none'}\n\n"
        f"Description:\n{strip_html(job.description)}"
    )[:MAX_INPUT_CHARS]
    return chat_json(client, load_prompt("extract_job"), text, JobExtraction)


def explain(
    client: ChatClient, job: Job, facts: MatchFacts, profile: ProfileExtraction
) -> Explanation:
    payload = {
        "job_title": job.title,
        "company": job.company,
        "match_score": facts.match,
        "matching_skills": facts.matching_skills,
        "missing_skills": facts.missing_skills,
        "experience_gap_years": facts.experience_gap_years,
        "their_goals": profile.goals,
    }
    return chat_json(
        client, load_prompt("explain"), "FACTS:\n" + json.dumps(payload, indent=2), Explanation
    )


def analyze(client: ChatClient, profile: Profile, job: Job) -> AnalyzeResponse:
    profile_facts = extract_profile(client, profile)
    job_facts = extract_job(client, job)
    facts = score(profile_facts, job_facts)
    words = explain(client, job, facts, profile_facts)
    return AnalyzeResponse(
        **facts.model_dump(),
        summary=words.summary,
        reasons=words.reasons,
        model=client.model,
    )
