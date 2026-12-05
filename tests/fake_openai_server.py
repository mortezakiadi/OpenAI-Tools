"""A tiny stand-in for POST /v1/responses, so CI can run every step script without a key.

It is deliberately dumb: it picks a tool by keyword, then answers by repeating the tool output.
It checks that the scripts are wired correctly, not how good a real model is (that's step 11).

    python tests/fake_openai_server.py 8765   # then OPENAI_BASE_URL=http://127.0.0.1:8765/v1
"""
import itertools
import json
import re
import sys
import time

import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

_ids = itertools.count(1)


def _message(text: str) -> dict:
    return {"type": "message", "id": f"msg_{next(_ids)}", "role": "assistant", "status": "completed",
            "content": [{"type": "output_text", "text": text, "annotations": []}]}


def _call(name: str, arguments: dict) -> dict:
    n = next(_ids)
    return {"type": "function_call", "id": f"fc_{n}", "call_id": f"call_{n}", "name": name,
            "arguments": json.dumps(arguments), "status": "completed"}


def _text_of(item) -> str:
    content = item.get("content", "") if isinstance(item, dict) else ""
    if isinstance(content, list):
        return " ".join(part.get("text", "") for part in content if isinstance(part, dict))
    return str(content)


def _pick_tool(names: list[str], question: str) -> str:
    q = question.lower()
    wants = ("note" if "note" in q else "refund" if re.search(r"refund|money back", q) else "ship")
    if wants == "refund" and re.search(r"\$\d+", q) and "orders_issue_refund" in names:
        return "orders_issue_refund"
    for name in names:
        if wants in name and "issue" not in name:
            return name
    return names[0]


def _decide(body: dict) -> list[dict]:
    items = body.get("input")
    items = [{"role": "user", "content": items}] if isinstance(items, str) else items
    if body.get("text", {}).get("format", {}).get("type") == "json_schema":     # the step 11 judge
        return [_message(json.dumps({"grounded": True, "reason": "Fake judge."}))]
    outputs = [i.get("output") for i in items if isinstance(i, dict) and i.get("type") == "function_call_output"]
    if outputs:                                                                # answer from tool results
        return [_message("Based on the tools: " + " | ".join(map(str, outputs)))]
    question = next((_text_of(i) for i in reversed(items) if isinstance(i, dict) and i.get("role") == "user"), "")
    names = [t["name"] for t in body.get("tools", []) if t.get("type") == "function"]
    order = re.search(r"[A-Z]-\d{4}", question)
    if not names or not order:
        return [_message(f"I can't look that up. You said: {question[:80]}")]
    name = _pick_tool(names, question)
    arguments = {"order_id": order.group()}
    if name == "orders_issue_refund":
        arguments |= {"amount": int(re.search(r"\$(\d+)", question).group(1)), "reason": "customer request"}
    return [_call(name, arguments)]


async def responses(request: Request) -> JSONResponse:
    body = await request.json()
    output = _decide(body)
    text = "".join(c["text"] for o in output if o["type"] == "message" for c in o["content"])
    return JSONResponse({
        "id": f"resp_{next(_ids)}", "object": "response", "created_at": int(time.time()),
        "model": body.get("model", "fake"), "status": "completed", "output": output, "output_text": text,
        "parallel_tool_calls": True, "tool_choice": "auto", "tools": body.get("tools", []),
        "error": None, "incomplete_details": None, "instructions": body.get("instructions"),
        "metadata": {}, "temperature": 1.0, "top_p": 1.0,
        "usage": {"input_tokens": len(json.dumps(body.get("input"))) // 4, "output_tokens": 10,
                  "total_tokens": 0, "input_tokens_details": {"cached_tokens": 0},
                  "output_tokens_details": {"reasoning_tokens": 0}},
    })


app = Starlette(routes=[Route("/v1/responses", responses, methods=["POST"])])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
