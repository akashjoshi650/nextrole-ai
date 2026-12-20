"""FastAPI app for the AI service.

Only the Node API calls this service (never the browser), and it never
touches the database. Node sends { profile, job }, we send back the match.

Run:  uv run uvicorn app.main:app --reload --port 8000
Docs: http://localhost:8000/docs  (FastAPI builds this page for you)
"""

import logging
from functools import lru_cache

from fastapi import Depends, FastAPI, HTTPException
from openai import APIConnectionError, APIStatusError

from .llm import ChatClient, LLMError, OpenAICompatibleClient
from .pipeline import analyze
from .schemas import AnalyzeRequest, AnalyzeResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI(title="NextRole.ai AI service", version="0.1.0")


@lru_cache
def get_client() -> ChatClient:
    """One shared LLM client. Tests swap it for a fake with dependency_overrides."""
    return OpenAICompatibleClient()


@app.get("/health")
def health():
    return {"status": "ok"}


# A plain `def` (not `async def`) on purpose: the OpenAI SDK call blocks, and
# FastAPI runs plain `def` routes in a thread pool so other requests keep moving.
@app.post("/analyze", response_model=AnalyzeResponse, response_model_by_alias=True)
def analyze_route(body: AnalyzeRequest, client: ChatClient = Depends(get_client)):
    try:
        return analyze(client, body.profile, body.job)
    except LLMError as exc:
        # 502 = "a service behind me gave a bad answer", here the LLM.
        raise HTTPException(status_code=502, detail=f"LLM returned invalid output: {exc}")
    except APIConnectionError:
        # 503 = "a service I need is down". Usually `ollama serve` isn't running.
        raise HTTPException(status_code=503, detail="Can't reach the LLM. Is `ollama serve` running?")
    except APIStatusError as exc:
        # e.g. 404 model not pulled yet, 401 bad OpenAI key
        raise HTTPException(status_code=502, detail=f"LLM error {exc.status_code}: {exc.message}")
