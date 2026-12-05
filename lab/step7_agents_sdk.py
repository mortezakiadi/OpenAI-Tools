"""Step 7: the same agent with the OpenAI Agents SDK, plus a session that remembers.

The SDK runs the loop from step 3 for you. You still own the tools, the instructions and the limits.
"""
from agents import Agent, Runner, SQLiteSession

from common import get_model, trace
from sdk_tools import orders_get_refund_status, orders_get_shipping_status

agent = Agent(
    name="Order support",
    instructions="You help customers with their orders. Use the tools for facts; never guess.",
    model=get_model(),
    tools=[orders_get_shipping_status, orders_get_refund_status],
)

# A session stores the conversation for you. ":memory:" by default; pass db_path to keep it on disk.
session = SQLiteSession("learner-1")

for question in ["Where is my order A-1042?", "Has that one been refunded?"]:
    print(f"\n=== {question}")
    result = Runner.run_sync(agent, question, session=session, max_turns=6)
    for item in result.new_items:
        if item.type == "tool_call_item":
            trace("Model asked to run:", f"{item.raw_item.name}({item.raw_item.arguments})")
        elif item.type == "tool_call_output_item":
            trace("Tool returned:", item.output)
    print(result.final_output)

# The second question says "that one": only the session tells the model which order that is.
