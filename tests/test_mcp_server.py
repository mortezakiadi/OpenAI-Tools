"""The MCP server (step 8): tool list, annotations, rules, and the approval policy over real HTTP."""
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp
from conftest import ScriptedModel, sdk_call, sdk_message
from mcp import Client

import orders_mcp_server
from step8_mcp_agent import is_read_only, needs_approval

LAB = Path(__file__).parent.parent / "lab"


async def test_tools_and_annotations_in_memory():
    async with Client(orders_mcp_server.mcp) as client:
        tools = {t.name: t for t in (await client.list_tools()).tools}
        assert set(tools) == {"orders_get_shipping_status", "orders_get_refund_status", "orders_issue_refund"}
        assert is_read_only(tools["orders_get_shipping_status"])
        assert is_read_only(tools["orders_get_refund_status"])
        assert not is_read_only(tools["orders_issue_refund"])

        status = await client.call_tool("orders_get_shipping_status", {"order_id": "A-1042"})
        assert status.content[0].text == "Shipped, arriving Thursday"

        too_much = await client.call_tool("orders_issue_refund", {"order_id": "A-1042", "amount": 500, "reason": "x"})
        assert too_much.is_error


def _port_free(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


@pytest.fixture
def http_server():
    if not _port_free(8000):
        pytest.skip("port 8000 is busy")
    process = subprocess.Popen([sys.executable, str(LAB / "orders_mcp_server.py")],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        if not _port_free(8000):
            break
        time.sleep(0.1)
    yield "http://127.0.0.1:8000/mcp"
    process.terminate()
    process.wait(timeout=10)


async def test_agents_sdk_over_http_runs_reads_and_pauses_writes(http_server):
    model = ScriptedModel(
        [sdk_call("orders_get_shipping_status", {"order_id": "A-1042"}, "c1"),
         sdk_call("orders_issue_refund", {"order_id": "A-1042", "amount": 5, "reason": "late"}, "c2")],
        [sdk_message("unused")],
    )
    async with MCPServerStreamableHttp(params={"url": http_server}, require_approval=needs_approval) as server:
        agent = Agent(name="Order support", model=model, mcp_servers=[server])
        result = await Runner.run(agent, "Where is A-1042? Also refund $5.")
    assert [i.name for i in result.interruptions] == ["orders_issue_refund"]
    outputs = [str(i.output) for i in result.new_items if i.type == "tool_call_output_item"]
    assert any("Shipped, arriving Thursday" in o for o in outputs)
