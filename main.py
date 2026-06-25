"""Quick CLI demo: run the agent loop on a question.

Usage:
    uv run main.py "What is 12 * (3 + 4)?"
"""

import sys

from glassbox.agent import run_agent


def main() -> None:
    question = " ".join(sys.argv[1:]) or "What is 12 * (3 + 4)?"
    print(f"Q: {question}")
    print(f"A: {run_agent(question)}")


if __name__ == "__main__":
    main()
