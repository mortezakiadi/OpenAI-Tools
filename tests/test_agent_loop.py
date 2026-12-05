"""The hand-written loop: it must run only allowed tools, match results to calls, and stop."""
from conftest import FakeClient, fake_call, fake_response

from agent_loop import run_agent
from tool_specs import CLEAR_FUNCTIONS, CLEAR_TOOLS


def test_runs_the_tool_and_reports_back_with_the_same_call_id():
    client = FakeClient(
        fake_response(fake_call("orders_get_shipping_status", {"order_id": "A-1042"}, "call_7")),
        fake_response(text="It ships and arrives Thursday."),
    )
    run = run_agent("Where is A-1042?", CLEAR_TOOLS, CLEAR_FUNCTIONS, client=client, model="m", verbose=False)

    assert run.answer == "It ships and arrives Thursday."
    assert run.turns == 2
    assert run.tool_calls[0]["function"] == "get_order_status"
    sent_back = client.requests[1]["input"][-1]
    assert sent_back == {"type": "function_call_output", "call_id": "call_7", "output": "Shipped, arriving Thursday"}


def test_model_call_is_kept_in_history_before_the_result():
    client = FakeClient(
        fake_response(fake_call("orders_get_refund_status", {"order_id": "A-0977"})),
        fake_response(text="done"),
    )
    run_agent("Refund?", CLEAR_TOOLS, CLEAR_FUNCTIONS, client=client, model="m", verbose=False)
    second_input = client.requests[1]["input"]
    assert second_input[1].type == "function_call"           # the request the result answers
    assert second_input[2]["type"] == "function_call_output"


def test_unknown_tool_is_refused_not_run():
    client = FakeClient(fake_response(fake_call("delete_everything", {})), fake_response(text="ok"))
    run = run_agent("x", CLEAR_TOOLS, CLEAR_FUNCTIONS, client=client, model="m", verbose=False)
    assert run.tool_calls[0]["output"] == "Tool failed: unknown tool delete_everything"


def test_tool_errors_go_back_to_the_model_instead_of_crashing():
    def broken(order_id):
        raise RuntimeError("backend down")

    client = FakeClient(fake_response(fake_call("orders_get_shipping_status", {"order_id": "A-1"})),
                        fake_response(text="sorry"))
    run = run_agent("x", CLEAR_TOOLS, {"orders_get_shipping_status": broken}, client=client, model="m", verbose=False)
    assert run.tool_calls[0]["output"] == "Tool failed: backend down"
    assert run.answer == "sorry"


def test_turn_limit_stops_a_runaway_loop():
    call = fake_call("orders_get_shipping_status", {"order_id": "A-1042"})
    client = FakeClient(*[fake_response(call) for _ in range(3)])
    run = run_agent("x", CLEAR_TOOLS, CLEAR_FUNCTIONS, client=client, model="m", max_turns=3, verbose=False)
    assert run.answer == "Stopped: reached the turn limit."
    assert run.turns == 3


def test_instructions_are_only_sent_when_given():
    client = FakeClient(fake_response(text="a"), fake_response(text="b"))
    run_agent("x", CLEAR_TOOLS, CLEAR_FUNCTIONS, client=client, model="m", verbose=False)
    run_agent("x", CLEAR_TOOLS, CLEAR_FUNCTIONS, client=client, model="m", instructions="Be brief.", verbose=False)
    assert "instructions" not in client.requests[0]
    assert client.requests[1]["instructions"] == "Be brief."
