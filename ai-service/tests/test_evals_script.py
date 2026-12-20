import json

from evals import run_evals
from tests.fake_llm import FakeClient


def test_eval_script_runs_and_scores(capsys):
    fake = FakeClient()
    fake.replies["job"] = [json.dumps({"required_skills": ["Python", "FastAPI"], "nice_to_have_skills": []})]
    avg = run_evals.run(fake)
    out = capsys.readouterr().out
    assert "python-backend" in out and 0 < avg < 1
