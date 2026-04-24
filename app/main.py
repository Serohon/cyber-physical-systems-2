from typing import Any

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
DEFAULT_MODEL = "qwen2.5:0.5b"
REQUEST_TIMEOUT_SECONDS = 120

app = FastAPI(title="LLM Spam POC", version="1.0.0")


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, description="User prompt for the model")
    model: str = Field(DEFAULT_MODEL, description="Ollama model name")
    stream: bool = Field(False, description="Enable or disable streaming")


class GenerateResponse(BaseModel):
    """Outgoing response payload from the FastAPI proxy."""

    model: str
    response: str
    done: bool


def call_ollama(payload: GenerateRequest) -> dict[str, Any]:
    """Send a generation request to the local Ollama HTTP API and return its JSON response."""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": payload.model,
                "prompt": payload.prompt,
                "stream": payload.stream,
            },
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Cannot reach Ollama: {exc}") from exc

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail=f"Ollama error {response.status_code}: {response.text}",
        )

    try:
        return response.json()
    except ValueError as exc:
        raise HTTPException(status_code=502, detail="Ollama returned invalid JSON") from exc


@app.post("/generate", response_model=GenerateResponse)
def generate(request_data: GenerateRequest) -> GenerateResponse:
    """Proxy one inference request to Ollama and return a normalized API response."""

    ollama_raw = call_ollama(request_data)
    return GenerateResponse(
        model=ollama_raw.get("model", request_data.model),
        response=ollama_raw.get("response", ""),
        done=bool(ollama_raw.get("done", False)),
    )
