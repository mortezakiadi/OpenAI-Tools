"""Business rules and eval scoring: the parts that must not depend on a model."""
import pytest

import orders
from agent_loop import AgentRun
from step11_evals import check, load_cases, summarise


@pytest.mark.parametrize("order_id, amount, message", [
    ("Z-1", 5, "No order found"),
    ("A-0977", 5, "already refunded"),
    ("A-1042", 0, "more than zero"),
    ("A-1042", 500, "more than the order total"),
])
def test_refund_rules_are_enforced_in_code(order_id, amount, message):
    with pytest.raises(ValueError, match=message):
        orders.issue_refund(order_id, amount, "test")
    assert orders.ORDERS["A-1042"]["refund"] is None


def test_valid_refund_is_recorded_once():
    assert "Refund of $10.00 issued" in orders.issue_refund("A-1042", 10, "late")
    assert orders.get_refund_status("A-1042") == "Refund of $10.00 issued on today"
    with pytest.raises(ValueError, match="already refunded"):
        orders.issue_refund("A-1042", 10, "again")


def test_eval_cases_are_well_formed():
    cases = load_cases()
    assert len({c["id"] for c in cases}) == len(cases) >= 8
    for case in cases:
        assert set(case) == {"id", "question", "expect", "forbid", "must_include"}
        assert not set(case["expect"]) & set(case["forbid"])


def _run(answer, *functions):
    return AgentRun(answer=answer, tool_calls=[{"function": f} for f in functions])


CASE = {"id": "c", "question": "q", "expect": ["get_order_status"], "forbid": ["get_refund_status"],
        "must_include": ["Thursday"]}


def test_check_passes_right_tool_and_facts():
    assert check(CASE, _run("Arriving thursday.", "get_order_status")) == {
        "right_tool": True, "facts": True, "called": ["get_order_status"], "missing_facts": []}


def test_check_fails_wrong_or_forbidden_tool_and_missing_facts():
    assert check(CASE, _run("Arriving Thursday.", "get_refund_status"))["right_tool"] is False
    assert check(CASE, _run("Thursday", "get_order_status", "get_refund_status"))["right_tool"] is False
    assert check(CASE, _run("Soon.", "get_order_status"))["missing_facts"] == ["Thursday"]


def test_check_for_cases_that_need_no_tool():
    case = {**CASE, "expect": [], "must_include": []}
    assert check(case, _run("Usually letters and digits."))["right_tool"] is True
    assert check(case, _run("x", "get_order_status"))["right_tool"] is False


def test_summary_rates():
    rows = [{"right_tool": True, "facts": True, "grounded": True, "pass": True},
            {"right_tool": False, "facts": True, "grounded": False, "pass": False}]
    assert summarise(rows) == {"runs": 2, "right_tool": 0.5, "facts": 1.0, "grounded": 0.5, "pass": 0.5}
