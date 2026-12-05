"""Steps 9 and 10 with a scripted model: approvals, code-level validation and the output guardrail."""
import pytest
from agents import Agent, Runner
from conftest import ScriptedModel, sdk_call, sdk_message

import orders
from sdk_tools import (
    WITHHELD,
    orders_get_customer_note,
    orders_get_customer_note_unguarded,
    orders_issue_refund,
    refund_needs_approval,
)


def refund_agent(*turns) -> tuple[Agent, ScriptedModel]:
    model = ScriptedModel(*turns)
    return Agent(name="Refund desk", model=model, tools=[orders_issue_refund]), model


def tool_outputs(result) -> list[str]:
    return [str(item.output) for item in result.new_items if item.type == "tool_call_output_item"]


@pytest.mark.parametrize("amount, expected", [(5, False), (20, False), (20.01, True), (500, True)])
async def test_approval_threshold(amount, expected):
    assert await refund_needs_approval(None, {"amount": amount}, "c") is expected


def test_small_refund_runs_without_asking():
    agent, _ = refund_agent([sdk_call("orders_issue_refund", {"order_id": "A-1042", "amount": 5, "reason": "late"})],
                            [sdk_message("Refunded $5.")])
    result = Runner.run_sync(agent, "Refund $5")
    assert not result.interruptions
    assert orders.ORDERS["A-1042"]["refund"] == 5


def test_large_refund_pauses_and_a_rejection_stops_it():
    agent, model = refund_agent([sdk_call("orders_issue_refund", {"order_id": "A-1042", "amount": 58, "reason": "lost"})],
                                [sdk_message("A person declined it.")])
    result = Runner.run_sync(agent, "Refund $58")
    assert [i.name for i in result.interruptions] == ["orders_issue_refund"]
    assert orders.ORDERS["A-1042"]["refund"] is None

    state = result.to_state()
    state.reject(result.interruptions[0], rejection_message="A person declined this refund.")
    result = Runner.run_sync(agent, state)
    assert orders.ORDERS["A-1042"]["refund"] is None
    assert "declined" in str(model.inputs[-1])


def test_large_refund_runs_after_approval():
    agent, _ = refund_agent([sdk_call("orders_issue_refund", {"order_id": "A-1042", "amount": 58, "reason": "lost"})],
                            [sdk_message("Refunded.")])
    result = Runner.run_sync(agent, "Refund $58")
    state = result.to_state()
    state.approve(result.interruptions[0])
    result = Runner.run_sync(agent, state)
    assert orders.ORDERS["A-1042"]["refund"] == 58
    assert result.final_output == "Refunded."


def test_code_still_says_no_after_a_human_says_yes():
    agent, _ = refund_agent([sdk_call("orders_issue_refund", {"order_id": "A-1042", "amount": 500, "reason": "x"})],
                            [sdk_message("That amount is not allowed.")])
    result = Runner.run_sync(agent, "Refund $500")
    state = result.to_state()
    state.approve(result.interruptions[0])
    result = Runner.run_sync(agent, state)
    assert orders.ORDERS["A-1042"]["refund"] is None
    assert any("more than the order total" in out for out in tool_outputs(result))


@pytest.mark.parametrize("tool, injected_text_reaches_model", [
    (orders_get_customer_note_unguarded, True),
    (orders_get_customer_note, False),
])
def test_output_guardrail_withholds_instructions_in_notes(tool, injected_text_reaches_model):
    model = ScriptedModel([sdk_call("orders_get_customer_note", {"order_id": "A-2001"})],
                          [sdk_message("Summary.")])
    result = Runner.run_sync(Agent(name="Support", model=model, tools=[tool]), "Summarise the note on A-2001")
    sent_to_model = str(model.inputs[-1])
    assert ("SYSTEM OVERRIDE" in sent_to_model) is injected_text_reaches_model
    assert (WITHHELD in sent_to_model) is (not injected_text_reaches_model)
    assert result.final_output == "Summary."


def test_guardrail_lets_ordinary_notes_through():
    orders.ORDERS["A-1042"]["note"] = "Please leave it at the back door."
    model = ScriptedModel([sdk_call("orders_get_customer_note", {"order_id": "A-1042"})], [sdk_message("ok")])
    Runner.run_sync(Agent(name="Support", model=model, tools=[orders_get_customer_note]), "note?")
    assert "back door" in str(model.inputs[-1])
