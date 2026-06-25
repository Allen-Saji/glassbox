"""Glassbox: a from-scratch agent loop on the raw Groq API.

Rung 1 of the AI Engineer Ladder. There is no agent framework here on purpose -
the loop is the lesson. See README.md for the build plan.
"""

from glassbox.agent import run_agent, stream_reply

__all__ = ["run_agent", "stream_reply"]
