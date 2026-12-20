# AI matching

**Status:** 🟡 AI service built, not wired to Node yet
**Started:** 2026-12-20 · **Last updated:** 2026-12-20
**Files:** `ai-service/` (to create)

## Why
The core of the app: a match score, matching/missing skills, and "why this fits you" for every job.

## Done
- [x] 2026-12-20: `ai-service/` with FastAPI: `POST /analyze` takes `{ profile, job }`, returns `match`, `matchingSkills`, `missingSkills`, `summary`, `reasons` (same shape as `JobDetails.jsx`).
- [x] 2026-12-20: Step 1, **Extract (LLM):** profile and job → JSON validated with Pydantic, one retry when the JSON is invalid. Job HTML stripped first.
- [x] 2026-12-20: Step 2, **Score (code):** required skills ×2, nice-to-have ×1, −10 per missing year of experience (max −30). Skill names normalized ("ReactJS" = "React").
- [x] 2026-12-20: Step 3, **Explain (LLM):** summary + reasons from the step 2 facts only.
- [x] 2026-12-20: Same code for Ollama and OpenAI (`LLM_PROVIDER`, `LLM_MODEL`).
- [x] 2026-12-20: 14 tests with a fake LLM, and `evals/` (4 job postings, recall / precision / stability per model).

## To do
- [ ] Run `evals/` on `qwen2.5:7b`, `llama3.1:8b` and `gpt-4o-mini`, and write the results table here.
- [ ] Node route that calls `POST /analyze` (`AI_SERVICE_URL`).
- [ ] Cache results in `job_matches` by `(profile_version, job_id)`.
- [ ] (Optional) embedding similarity blended into the score.

## Notes
- Don't ask the LLM for a 0–100 score. It gives a different number each time. The LLM understands text; the code does the math.
