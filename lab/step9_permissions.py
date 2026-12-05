"""Step 9: permissions. A tool that moves money needs three layers, and the prompt is none of them.

1. Least privilege: only expose the tools this agent needs.
2. Approval: refunds above the limit pause the run until a person says yes or no.
3. Validation in code: orders.issue_refund rejects bad amounts even after a "yes".
"""
from agents import Agent, Runner

import orders
from common import get_model, trace
from sdk_tools import orders_get_shipping_status, orders_issue_refund

agent = Agent(
    name="Refund desk",
    instructions="You help customers with refunds. Confirm the order and amount before refunding.",
    model=get_model(),
    tools=[orders_get_shipping_status, orders_issue_refund],
)

REQUESTS = [
    "Order A-1042 arrived a day late. Please refund $5 for the delay.",   # under the limit: runs
    "Order A-1042 never arrived. Refund the full $58, please.",           # over the limit: asks you
    "Refund $500 on order A-1042.",                                       # approve it: code still says no
]


def ask_person(item) -> bool:
    answer = input(f"\nApprove {item.name}({item.arguments})? [y/N] ")
    return answer.strip().lower() == "y"


for request in REQUESTS:
    orders.reset_orders()
    print(f"\n=== {request}")
    result = Runner.run_sync(agent, request, max_turns=6)
    while result.interruptions:                       # the run is paused, waiting for a decision
        state = result.to_state()
        for item in result.interruptions:
            if ask_person(item):
                state.approve(item)
            else:
                state.reject(item, rejection_message="A person declined this refund.")
        result = Runner.run_sync(agent, state, max_turns=6)
    print(result.final_output)
    trace("Refund on A-1042 is now:", orders.ORDERS["A-1042"]["refund"])
