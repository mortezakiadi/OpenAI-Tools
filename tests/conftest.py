"""Offline test setup: no API key, no network. A scripted model stands in for the real one."""
import json
from types import SimpleNamespace

import pytest
from agents import Model, ModelResponse, Usage, set_tracing_disabled
from openai.types.responses import ResponseFunctionToolCall, ResponseOutputMessage, ResponseOutputText

import orders

set_tracing_disabled(True)


@pytest.fixture(autouse=True)
def fresh_orders():
    orders.reset_orders()
    yield
    orders.reset_orders()


# --- Fakes for the hand-written Responses API loop (steps 3-6, 11) --------------------------

def fake_call(name: str, arguments: dict, call_id: str = "call_1"):
    return SimpleNamespace(type="function_call", name=name, arguments=json.dumps(arguments), call_id=call_id)


def fake_response(*calls, text: str = ""):
    output = list(calls) or [SimpleNamespace(type="message")]
    return SimpleNamespace(output=output, output_text=text)


class FakeClient:
    """Returns scripted responses in order and records every request."""

    def __init__(self, *responses):
        self._responses = list(responses)
        self.requests = []
        self.responses = self

    def create(self, **request):
        self.requests.append({**request, "input": list(request["input"])})
        return self._responses.pop(0)


# --- Fakes for the Agents SDK (steps 7-10) ---------------------------------------------------

def sdk_call(name: str, arguments: dict, call_id: str = "call_1") -> ResponseFunctionToolCall:
    return ResponseFunctionToolCall(type="function_call", id=f"fc_{call_id}", call_id=call_id,
                                    name=name, arguments=json.dumps(arguments), status="completed")


def sdk_message(text: str) -> ResponseOutputMessage:
    return ResponseOutputMessage(type="message", id="msg_1", role="assistant", status="completed",
                                 content=[ResponseOutputText(type="output_text", text=text, annotations=[])])


class ScriptedModel(Model):
    """An Agents SDK model that plays back a fixed list of turns and records what it was sent."""

    def __init__(self, *turns):
        self._turns = list(turns)
        self.inputs = []

    async def get_response(self, system_instructions, input, model_settings, tools, output_schema,
                           handoffs, tracing, *, previous_response_id=None, conversation_id=None,
                           prompt=None, **kwargs):
        self.inputs.append(input)
        return ModelResponse(output=self._turns.pop(0), usage=Usage(), response_id=None)

    def stream_response(self, *args, **kwargs):
        raise NotImplementedError
