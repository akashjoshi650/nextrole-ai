import json

from fastapi.testclient import TestClient

from app.main import app, get_client
from app.pipeline import strip_html
from tests.fake_llm import FakeClient

BODY = {
    "profile": {"about": "I want to move into AI engineering.", "skills": ["Docker"], "resumeText": "3 years of Python, FastAPI, React."},
    "job": {"id": 7, "title": "AI Engineer", "company": "Acme", "description": "<p>Build <b>LLM</b> apps&nbsp;with Python.</p><ul><li>FastAPI</li></ul>"},
}


def call(fake):
    app.dependency_overrides[get_client] = lambda: fake
    try:
        return TestClient(app).post("/analyze", json=BODY)
    finally:
        app.dependency_overrides.clear()


def test_analyze_returns_ui_shape():
    fake = FakeClient()
    res = call(fake)
    assert res.status_code == 200
    data = res.json()
    # camelCase keys, same as JobDetails.jsx uses
    assert {"match", "matchingSkills", "missingSkills", "summary", "reasons"} <= data.keys()
    assert data["missingSkills"] == ["LLMs"]
    # user-typed "Docker" counts even though the LLM didn't extract it
    assert "Docker" in data["matchingSkills"]
    # required: 3 of 4 matched (6/8) + nice: 2 of 2 (2/2) = 8/10 = 80, minus 1 year gap (10) = 70
    assert data["match"] == 70
    assert data["model"] == "fake-model"


def test_job_html_is_stripped_before_the_llm_sees_it():
    fake = FakeClient()
    call(fake)
    job_prompt = next(m for step, m in fake.calls if step == "job")[1]["content"]
    assert "<p>" not in job_prompt and "LLM apps with Python." in job_prompt


def test_explain_step_gets_computed_facts_not_raw_resume():
    fake = FakeClient()
    call(fake)
    explain_prompt = next(m for step, m in fake.calls if step == "explain")[1]["content"]
    assert '"match_score": 70' in explain_prompt
    assert "3 years of Python" not in explain_prompt


def test_bad_json_is_retried_once():
    fake = FakeClient()
    fake.replies["job"] = ['{"required_skills": "Python"}', fake.replies["job"][0]]
    res = call(fake)
    assert res.status_code == 200
    assert sum(1 for step, _ in fake.calls if step == "job") == 2


def test_still_bad_after_retry_gives_502():
    fake = FakeClient()
    fake.replies["explain"] = ["not json at all"]
    res = call(fake)
    assert res.status_code == 502


def test_strip_html():
    assert strip_html("<h2>Role</h2><p>Use &amp; love <b>React</b></p>") == "Role\nUse & love React"


def test_llm_down_gives_503():
    import httpx
    from openai import APIConnectionError

    class DownClient(FakeClient):
        def complete(self, messages, json_mode):
            raise APIConnectionError(request=httpx.Request("POST", "http://localhost:11434/v1"))

    res = call(DownClient())
    assert res.status_code == 503
    assert "ollama serve" in res.json()["detail"]
