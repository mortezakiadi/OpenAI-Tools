"""The step 3 loop as a reusable function, so later steps change only the tools.

Returns an AgentRun with the answer and every tool call, so step 11 can grade behaviour,
not just the final text.
"""
import json
from dataclasses import dataclass, field

from common import get_client, get_model, trace


@dataclass
class AgentRun:
    answer: str = ""
    tool_calls: list[dict] = field(default_factory=list)  # {"tool", "function", "arguments", "output"}
    turns: int = 0


def run_agent(question: str, tools: list, tool_functions: dict, *, max_turns: int = 6,
              instructions: str | None = None, client=None, model: str | None = None,
              verbose: bool = True) -> AgentRun:
    client = client or get_client()
    model = model or get_model()
    request = {"model": model, "tools": tools}
    if instructions:
        request["instructions"] = instructions

    items: list = [{"role": "user", "content": question}]
    run = AgentRun()
    for turn in range(max_turns):                       # never loop forever
        response = client.responses.create(input=items, **request)
        items += response.output                        # the API is stateless: keep every item
        calls = [item for item in response.output if item.type == "function_call"]
        run.turns = turn + 1
        if verbose:
            trace(f"turn {turn}:", f"{len(calls)} tool call(s)")
        if not calls:                                   # no requests left: the answer is ready
            run.answer = response.output_text
            return run
        for call in calls:                              # the model can ask for several at once
            function = tool_functions.get(call.name)    # allow-list: only what we chose to expose
            output = _run_tool(function, call, verbose)
            run.tool_calls.append({
                "tool": call.name,
                "function": function.__name__ if function else None,
                "arguments": call.arguments,
                "output": output,
            })
            items.append({"type": "function_call_output", "call_id": call.call_id, "output": output})
    run.answer = "Stopped: reached the turn limit."
    return run


def _run_tool(function, call, verbose: bool) -> str:
    if verbose:
        trace("Model asked to run:", f"{call.name}({call.arguments})")
    if function is None:
        output = f"Tool failed: unknown tool {call.name}"
    else:
        try:
            output = str(function(**json.loads(call.arguments)))
        except Exception as exc:                        # tell the model, don't crash the loop
            output = f"Tool failed: {exc}"
    if verbose:
        trace("Our code returned:", output)
    return output
