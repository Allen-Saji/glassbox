"""Groq client factory and model defaults.

The client is created lazily so that importing the package never requires a key.
Only actually calling the model does. This keeps tests and imports cheap.
"""

from __future__ import annotations

import os
from functools import lru_cache

from dotenv import load_dotenv
from groq import Groq

load_dotenv()  # load GROQ_API_KEY (and friends) from a local .env if present

# A model that is reliable at tool calling on Groq's free tier. Override with
# GROQ_MODEL in your environment to swap it without touching the code.
DEFAULT_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


@lru_cache(maxsize=1)
def get_client() -> Groq:
    """Return a cached Groq client, or raise a clear error if the key is missing."""
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your key, "
            "or export GROQ_API_KEY in your shell."
        )
    return Groq()
