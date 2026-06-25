"""Tool definitions (the schema the model sees) and the dispatcher that runs them.

A tool is a plain Python function plus an OpenAI-style JSON schema. To add one:
write the function, append its schema to TOOLS, and register it in _DISPATCH.
"""

from __future__ import annotations

import ast
import operator
from datetime import datetime, timezone

# --- tool implementations ---------------------------------------------------

# Safe arithmetic: parse to an AST and walk it, so we never call eval() on text
# the model produced.
_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.operand))
    raise ValueError("unsupported expression")


def calculator(expression: str) -> str:
    """Evaluate a basic arithmetic expression, safely."""
    tree = ast.parse(expression, mode="eval")
    return str(_eval_node(tree.body))


def current_time() -> str:
    """Return the current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


# --- schemas the model sees -------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a basic arithmetic expression, e.g. '12 * (3 + 4)'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The arithmetic expression to evaluate.",
                    },
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "current_time",
            "description": "Get the current date and time in UTC.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

_DISPATCH = {
    "calculator": lambda args: calculator(args["expression"]),
    "current_time": lambda args: current_time(),
}


def run_tool(name: str, args: dict) -> str:
    """Run the named tool with parsed args and return its string output.

    Errors are returned as text so the model can see and recover from them,
    rather than crashing the loop.
    """
    if name not in _DISPATCH:
        return f"error: unknown tool '{name}'"
    try:
        return _DISPATCH[name](args)
    except Exception as exc:
        return f"error: {exc}"
