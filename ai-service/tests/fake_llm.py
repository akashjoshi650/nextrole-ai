"""A fake LLM for tests: returns canned JSON based on which prompt it gets.

This lets the tests run in a second, with no model, no API key and no internet.
"""

import json


class FakeClient:
    model = "fake-model"

    def __init__(self, replies: dict[str, list[str]] | None = None):
        # replies maps a step name to the answers to give, in order
        self.replies = replies or {
            "profile": [json.dumps({
                "skills": ["ReactJS", "Python", "FastAPI", "SQL"],
                "years_experience": 3,
                "roles": ["Software Engineer"],
                "goals": ["AI engineering"],
            })],
            "job": [json.dumps({
                "required_skills": ["Python", "FastAPI", "LLMs", "React"],
                "nice_to_have_skills": ["Docker", "SQL"],
                "min_years_experience": 4,
                "level": "Mid Level",
            })],
            "explain": [json.dumps({
                "summary": "Good fit, with LLM experience to build.",
                "reasons": ["You already use Python and FastAPI", "Matches your AI engineering goal"],
            })],
        }
        self.calls: list[tuple[str, list[dict]]] = []

    def complete(self, messages, json_mode):
        system = messages[0]["content"]
        step = "profile" if "job seeker's profile" in system else (
            "job" if "job posting" in system else "explain")
        self.calls.append((step, messages))
        answers = self.replies[step]
        # give the next answer; repeat the last one if we run out
        n = sum(1 for s, _ in self.calls if s == step) - 1
        return answers[min(n, len(answers) - 1)]
