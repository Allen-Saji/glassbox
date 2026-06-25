"""The agent loop - the whole point of Glassbox.

`run_agent` drives the model/tool back-and-forth until the model stops asking
for tools. `stream_reply` is a single streamed completion for the API layer.
"""

from __future__ import annotations

import json
from collections.abc import Iterator

from glassbox.client import DEFAULT_MODEL, get_client
from glassbox.tools import TOOLS, run_tool

SYSTEM_PROMPT = (
    "You are a precise assistant. When a calculation or the current time is "
    "needed, use the provided tools rather than guessing. Show the final answer "
    "plainly."
)

# Safety rail: stop a misbehaving model from looping on tools forever.
MAX_TURNS = 8


def run_agent(question: str, model: str = DEFAULT_MODEL) -> str:
    """Run the agent loop on a single question and return the final text answer."""
    client = get_client()
    messages: list = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    for _ in range(MAX_TURNS):
        resp = client.chat.completions.create(
            model=model,
            max_tokens=1024,
            messages=messages,
            tools=TOOLS,
        )
        msg = resp.choices[0].message

        if not msg.tool_calls:
            return msg.content or ""

        # The assistant turn carries the tool_calls; it must go back verbatim so
        # the model sees its own request alongside our results.
        messages.append(msg)

        for call in msg.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            output = run_tool(call.function.name, args)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,  # must match the request
                    "content": output,
                }
            )

    raise RuntimeError(f"agent did not finish within {MAX_TURNS} turns")


def stream_reply(prompt: str, model: str = DEFAULT_MODEL) -> Iterator[str]:
    """Yield text chunks for a single streamed, tool-free completion.

    Combining streaming with the tool loop means reassembling tool_calls from
    deltas; that is a deliberate later enhancement, kept out of Rung 1 scope.
    """
    client = get_client()
    stream = client.chat.completions.create(
        model=model,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )
    for chunk in stream:
        text = chunk.choices[0].delta.content
        if text:
            yield text
