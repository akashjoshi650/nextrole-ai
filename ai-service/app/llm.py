"""One small wrapper around the LLM, used by every step.

Ollama serves an OpenAI-compatible API at http://localhost:11434/v1, so the
same `openai` SDK code talks to both. Switch with env vars only:

    LLM_PROVIDER=ollama   LLM_MODEL=qwen2.5:7b      (default, free, local)
    LLM_PROVIDER=openai   LLM_MODEL=gpt-4o-mini     (needs OPENAI_API_KEY)

`chat_json()` is the important part. It:
1. asks for JSON only (`response_format={"type": "json_object"}`),
2. parses and validates the answer with a Pydantic model,
3. if validation fails, sends the error back to the model and tries once
   more. Small local models often get the shape slightly wrong the first time.
4. logs every call (model, time taken, size) so you can debug prompts.
"""

import json
import logging
import os
import time
from typing import Protocol, TypeVar

from pydantic import BaseModel, ValidationError

log = logging.getLogger("ai-service.llm")

T = TypeVar("T", bound=BaseModel)

DEFAULT_MODELS = {"ollama": "qwen2.5:7b", "openai": "gpt-4o-mini"}


class LLMError(RuntimeError):
    """The model didn't return valid JSON for the schema, even after a retry."""


class ChatClient(Protocol):
    """Anything that can send messages and return the reply text.

    The real one wraps the OpenAI SDK. Tests pass a fake one, so they run
    without a model, an API key or the internet.
    """

    model: str

    def complete(self, messages: list[dict], json_mode: bool) -> str: ...


class OpenAICompatibleClient:
    def __init__(self, provider: str | None = None, model: str | None = None):
        from openai import OpenAI

        provider = (provider or os.getenv("LLM_PROVIDER", "ollama")).lower()
        if provider == "ollama":
            self._client = OpenAI(
                base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
                api_key="ollama",  # Ollama ignores it, but the SDK needs a value
            )
        elif provider == "openai":
            self._client = OpenAI()  # reads OPENAI_API_KEY
        else:
            raise ValueError(f"Unknown LLM_PROVIDER {provider!r}, use 'ollama' or 'openai'")
        self.model = model or os.getenv("LLM_MODEL") or DEFAULT_MODELS[provider]

    def complete(self, messages: list[dict], json_mode: bool) -> str:
        kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
        response = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0,  # same input -> (nearly) same output
            **kwargs,
        )
        return response.choices[0].message.content or ""


def chat_json(client: ChatClient, system: str, user: str, schema: type[T]) -> T:
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    last_error = ""
    for attempt in (1, 2):
        start = time.perf_counter()
        raw = client.complete(messages, json_mode=True)
        log.info(
            "llm call model=%s schema=%s attempt=%d ms=%d chars_in=%d chars_out=%d",
            client.model, schema.__name__, attempt,
            (time.perf_counter() - start) * 1000, len(system) + len(user), len(raw),
        )
        try:
            return schema.model_validate(json.loads(raw))
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = str(exc)
            log.warning("invalid JSON for %s: %s", schema.__name__, last_error)
            messages += [
                {"role": "assistant", "content": raw},
                {
                    "role": "user",
                    "content": "That JSON was invalid:\n"
                    f"{last_error}\nReply again with only valid JSON in the requested shape.",
                },
            ]
    raise LLMError(f"{schema.__name__}: {last_error}")
