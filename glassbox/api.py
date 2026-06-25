"""FastAPI app exposing the agent over HTTP.

    GET  /health        liveness check
    GET  /chat?q=...    stream a plain reply token-by-token over SSE (no tools)
    POST /agent         run the full tool-using loop, return the final answer

Run it with:  uv run uvicorn glassbox.api:app --reload
"""

from __future__ import annotations

from collections.abc import Iterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from glassbox.agent import run_agent, stream_reply

app = FastAPI(title="Glassbox", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


def _sse(prompt: str) -> Iterator[str]:
    for text in stream_reply(prompt):
        yield f"data: {text}\n\n"
    yield "data: [DONE]\n\n"


@app.get("/chat")
def chat(q: str) -> StreamingResponse:
    """Stream a plain (tool-free) reply over Server-Sent Events."""
    return StreamingResponse(_sse(q), media_type="text/event-stream")


class AgentRequest(BaseModel):
    question: str


@app.post("/agent")
def agent(req: AgentRequest) -> dict:
    """Run the full tool-using agent loop and return the final answer."""
    return {"answer": run_agent(req.question)}
