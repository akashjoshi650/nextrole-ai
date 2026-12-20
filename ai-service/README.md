# AI service (Python + FastAPI)

Takes `{ profile, job }` and returns the match the React `JobDetails` panel shows:
`match`, `matchingSkills`, `missingSkills`, `summary`, `reasons`.

```
Resume ─► 1. EXTRACT (LLM) ─┐
                            ├─► 2. SCORE (code) ─► 3. EXPLAIN (LLM) ─► response
Job    ─► 1. EXTRACT (LLM) ─┘
```

| File | What it does | What you learn |
| --- | --- | --- |
| `app/schemas.py` | Pydantic models for the API and for every LLM answer | Structured outputs, validation, camelCase aliases |
| `app/llm.py` | One OpenAI-SDK client for Ollama **and** OpenAI; `chat_json()` validates JSON and retries once | JSON mode, retry-on-invalid, logging LLM calls |
| `prompts/*.txt` | The three prompts, kept out of the code | Prompt design, comparing prompt versions |
| `app/pipeline.py` | Strips job HTML, runs extract → score → explain | Pipelines, why the explain step only gets computed facts |
| `app/scoring.py` | The match formula (required ×2, nice-to-have ×1, experience penalty) | Why the LLM must not do the math |
| `app/skills.py` | Turns "ReactJS", "react.js" into "react" | Normalizing messy LLM output |
| `tests/` | 14 tests with a **fake LLM**, so they run in under a second with no model | Testing code that calls an LLM |
| `evals/` | 4 job postings with the skills we expect, scored per model | Evals: recall, precision, stability |

## Run it

```bash
cd ai-service
uv sync                      # installs the packages in pyproject.toml
cp .env.example .env         # pick the model here

ollama pull qwen2.5:7b       # once
ollama serve                 # in another terminal

uv run uvicorn app.main:app --reload --port 8000 --env-file .env
```

Open http://localhost:8000/docs, pick `POST /analyze`, press "Try it out" and send:

```json
{
  "profile": {
    "about": "SDE1 with 3 years of experience, moving into AI engineering.",
    "skills": ["React", "Python", "FastAPI"],
    "resumeText": "Built REST APIs with FastAPI and PostgreSQL. React frontends. Docker."
  },
  "job": {
    "title": "AI Engineer",
    "company": "Acme",
    "description": "<p>Must have: Python, FastAPI, LLMs, RAG. Nice: Docker, AWS. 3+ years.</p>"
  }
}
```

## Test it

```bash
uv run pytest                                 # fast, no model needed
uv run python -m evals.run_evals              # real model, from .env
LLM_MODEL=llama3.1:8b uv run --env-file .env python -m evals.run_evals   # compare another model
```

## Errors you may see

- **503 "Can't reach the LLM"**: `ollama serve` isn't running, or `OLLAMA_BASE_URL` is wrong.
- **502 "LLM error 404"**: the model isn't pulled yet. Run `ollama pull <model>`.
- **502 "LLM returned invalid output"**: the model gave bad JSON twice. Try a bigger model or tighten the prompt.

## Next steps

1. Node: add `POST /api/jobs/:id/match` in `jobs_api` that sends `{ profile, job }` here (`AI_SERVICE_URL`).
2. Cache results in the database by `(profile_version, job_id)` so each pair is analyzed once.
3. Cache job extractions by job id. They don't change when the profile changes.
4. Run `evals/` on two local models and OpenAI, and write the table in `features/13-ai-matching.md`.
