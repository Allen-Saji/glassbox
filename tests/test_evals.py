"""Starter eval suite.

Evals are tests that score the agent's behaviour. The pure-logic tests always
run. The live cases hit the Groq API, so they skip unless GROQ_API_KEY is set -
that keeps `uv run pytest` green in a fresh checkout while still giving you real
evals once your key is in place.
"""

import os

import pytest

from glassbox.agent import run_agent
from glassbox.tools import calculator, run_tool

requires_key = pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY"),
    reason="set GROQ_API_KEY to run live eval cases",
)

# --- pure unit tests (no API, always run) -----------------------------------


def test_calculator_is_correct():
    assert calculator("12 * (3 + 4)") == "84"
    assert calculator("100 / 4") == "25.0"
    assert calculator("2 ** 10") == "1024"


def test_run_tool_reports_unknown_tool():
    assert "unknown tool" in run_tool("does_not_exist", {})


def test_run_tool_surfaces_errors_as_text():
    # bad expression should come back as an error string, not raise
    assert run_tool("calculator", {"expression": "import os"}).startswith("error:")


# --- live evals (need a key) ------------------------------------------------

CASES = [
    {"q": "What is 12 * (3 + 4)?", "expect": "84"},
    {"q": "What is 100 / 4?", "expect": "25"},
    {"q": "What is 256 - 100?", "expect": "156"},
]


@requires_key
@pytest.mark.parametrize("case", CASES, ids=[c["q"] for c in CASES])
def test_agent_returns_expected_answer(case):
    answer = run_agent(case["q"])
    assert case["expect"] in answer
