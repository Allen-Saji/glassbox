# Glassbox

A tiny AI agent built by hand on the raw Groq API (OpenAI-compatible). No agent
framework hides the loop - that is the point. Rung 1 of the AI Engineer Ladder.

It does three things, all by hand:

1. **Agent loop** - the model can answer, or ask to run a tool; our code runs the
   tool and feeds the result back until the model is done.
2. **HTTP API** - a small FastAPI server, with replies streaming over SSE.
3. **Evals** - tests that score whether the agent did the right thing.

It runs for free on Groq's free tier. Rate limits, not cost, are the only gate.

## Requirements

- Python 3.14 (pinned in `.python-version`)
- [uv](https://docs.astral.sh/uv/) for env + dependency management
- A free [Groq](https://console.groq.com) API key

## Setup

```bash
# install the pinned Python and create the venv + install deps
uv sync

# add your key
cp .env.example .env
# then edit .env and paste your GROQ_API_KEY
```

## Run it

```bash
# 1. CLI demo - run the full tool-using loop on one question
uv run main.py "What is 12 * (3 + 4)?"

# 2. The API server
uv run uvicorn glassbox.api:app --reload

#    stream a plain reply over SSE:
curl -N "http://127.0.0.1:8000/chat?q=Say%20hello%20in%20one%20line"

#    run the tool-using agent loop:
curl -X POST http://127.0.0.1:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"question": "What is 256 - 100?"}'
```

## Evals

```bash
uv run pytest
```

Pure-logic tests always run. The live cases that call the model are skipped until
`GROQ_API_KEY` is set, then they score the agent end to end.

## Layout

```
glassbox/
  client.py   Groq client factory + default model (lazy: import needs no key)
  tools.py    tool schemas + safe implementations + run_tool dispatcher
  agent.py    run_agent() loop (the heart) + stream_reply()
  api.py      FastAPI app: /health, /chat (SSE), /agent
main.py       CLI demo
tests/        the eval suite
```

## Scope

In: one model, the raw Groq API, a couple of simple tools, the manual loop, SSE
streaming, a small eval suite. Out (later rungs): LangChain or any agent
framework, RAG, a database, a UI, auth, multiple agents, fine-tuning.

## Notes

- The default model is `llama-3.3-70b-versatile`. Override with `GROQ_MODEL`.
  Confirm the current model IDs and free-tier rate limits in the Groq console;
  Groq rotates models fairly often.
- Streaming over `/chat` is tool-free on purpose. Combining streaming with the
  tool loop means reassembling tool calls from deltas - a deliberate later step.
