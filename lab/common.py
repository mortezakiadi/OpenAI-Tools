"""Shared setup for every step. Prepared before the session, never typed live."""
import os
import sys
from functools import cache

from openai import OpenAI


def require_env() -> None:
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY is not set. Run: export OPENAI_API_KEY=...  "
                 "(never commit it or show it on screen)")
    if not os.environ.get("OPENAI_MODEL"):
        sys.exit("OPENAI_MODEL is not set. Copy a current model ID from the OpenAI models page, "
                 "then run: export OPENAI_MODEL=...")


@cache
def get_client() -> OpenAI:
    require_env()
    return OpenAI()


def get_model() -> str:
    require_env()
    return os.environ["OPENAI_MODEL"]


def tool_spec(name: str, description: str, properties: dict) -> dict:
    """A Responses API function tool with a strict schema: every field required, nothing extra.

    strict=True means the model's arguments always match the schema, so our code can trust
    the shape of what it receives (not the values: those still get checked in orders.py).
    """
    return {
        "type": "function",
        "name": name,
        "description": description,
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": list(properties),
            "additionalProperties": False,
        },
    }


ORDER_ID = {"type": "string", "description": "Order ID, for example A-1042"}


def trace(label: str, value: object = "") -> None:
    """Print what is happening in the loop, in a colour the room can read."""
    print(f"\033[1;33m{label}\033[0m {value}")
