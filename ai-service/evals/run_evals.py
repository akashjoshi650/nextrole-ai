"""Measure how well the job-extraction step works on a model.

Run it against two models and compare:

    LLM_PROVIDER=ollama LLM_MODEL=qwen2.5:7b  uv run python -m evals.run_evals
    LLM_PROVIDER=ollama LLM_MODEL=llama3.1:8b uv run python -m evals.run_evals
    LLM_PROVIDER=openai LLM_MODEL=gpt-4o-mini uv run python -m evals.run_evals

For each case in cases.json it reports:
- recall:    of the skills we expected, how many the model found
- precision: of the skills the model found, how many we expected
- stable:    whether a second run gives exactly the same skills

Add a case every time you see the model get something wrong. That list
becomes your test set, and it tells you whether a prompt change helped.
"""

import json
import sys
import time
from pathlib import Path

from app.llm import ChatClient, OpenAICompatibleClient
from app.pipeline import extract_job
from app.schemas import Job
from app.skills import normalize

CASES = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))


def keys(skills):
    return {normalize(s) for s in skills}


def run(client: ChatClient) -> float:
    print(f"model: {client.model}\n")
    print(f"{'case':<16} {'recall':>7} {'precision':>10} {'stable':>7} {'secs':>6}  missed / extra")
    recalls = []
    for case in CASES:
        job = Job(**case["job"])
        start = time.perf_counter()
        first = extract_job(client, job)
        secs = time.perf_counter() - start
        second = extract_job(client, job)

        expected = keys(case["expected_required"] + case["expected_nice"])
        found = keys(first.required_skills + first.nice_to_have_skills)
        again = keys(second.required_skills + second.nice_to_have_skills)

        recall = len(expected & found) / len(expected) if expected else 1.0
        precision = len(expected & found) / len(found) if found else 0.0
        recalls.append(recall)
        missed = sorted(expected - found)
        extra = sorted(found - expected)
        print(f"{case['name']:<16} {recall:>7.0%} {precision:>10.0%} {str(found == again):>7} {secs:>6.1f}  {missed} / {extra}")

    avg = sum(recalls) / len(recalls)
    print(f"\naverage recall: {avg:.0%}")
    return avg


if __name__ == "__main__":
    sys.exit(0 if run(OpenAICompatibleClient()) >= 0 else 1)
