"""Step 8b: the same agent, but the tools now come from the MCP server.

Start the server in another terminal first:
    uv run python lab/orders_mcp_server.py

Then connect Codex to the same server (see the README, "Codex"): one server, two clients,
and both follow the same rule: read-only tools run, anything else asks a person first.
"""
import asyncio

from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp

from common import get_model, trace

QUESTION = "Where is order A-1042, and was order A-0977 refunded?"


def is_read_only(tool) -> bool:
    return bool(tool.annotations and tool.annotations.read_only_hint)


def needs_approval(ctx, agent, tool) -> bool:
    """Same policy as Codex's "writes" approval mode: ask for anything not marked read-only."""
    return not is_read_only(tool)


async def main() -> None:
    async with MCPServerStreamableHttp(
        params={"url": "http://127.0.0.1:8000/mcp"},
        name="orders",
        cache_tools_list=True,
        require_approval=needs_approval,
    ) as server:
        # 1. Discover the tools instead of hand-writing them.
        tools = await server.list_tools()
        for tool in tools:
            trace("Discovered over MCP:", f"{tool.name} (read-only: {is_read_only(tool)})")

        # 2. Same agent as step 7. The only change: tools come from the server.
        agent = Agent(
            name="Order support",
            instructions="You help customers with their orders. Use the tools for facts; never guess.",
            model=get_model(),
            mcp_servers=[server],
        )
        result = await Runner.run(agent, QUESTION, max_turns=6)
        for item in result.new_items:
            if item.type == "tool_call_item":
                trace("Model asked to run:", f"{item.raw_item.name}({item.raw_item.arguments})")
        if result.interruptions:   # only happens if the model reaches for a tool that is not read-only
            trace("Paused for approval:", [f"{i.name}({i.arguments})" for i in result.interruptions])
            print("Step 9 shows how to approve or reject. Try asking for a refund here.")
        else:
            print("\n" + str(result.final_output))


if __name__ == "__main__":
    asyncio.run(main())
