"""Step 3: the agent loop. Ask -> Remember -> Stop? -> Run -> Report back -> (repeat)"""
import json

from common import get_client, get_model, trace
from orders import get_order_status
from tool_specs import SHIPPING_TOOL

client, model = get_client(), get_model()
tools = [SHIPPING_TOOL]
TOOL_FUNCTIONS = {"orders_get_shipping_status": get_order_status}

items = [{"role": "user", "content": "Where is my order A-1042?"}]

# 1. LIMIT: never loop forever.
for turn in range(5):
    # 2. ASK AND REMEMBER: call the model with the tools, then keep everything it returned.
    response = client.responses.create(model=model, input=items, tools=tools)
    items += response.output
    calls = [item for item in response.output if item.type == "function_call"]
    trace(f"turn {turn}:", f"{len(calls)} tool call(s)")

    # 3. STOP CHECK: no tool requests means the answer is ready.
    if not calls:
        print("\n" + response.output_text)
        break

    # 4. RUN THE TOOLS: our code runs them, only from the allow-list.
    for call in calls:
        trace("Model asked to run:", f"{call.name}({call.arguments})")
        function = TOOL_FUNCTIONS.get(call.name)
        try:
            output = function(**json.loads(call.arguments)) if function else f"Unknown tool {call.name}"
        except Exception as exc:
            output = f"Tool failed: {exc}"
        trace("Our code returned:", output)

        # 5. REPORT BACK: one result per request, matched by call_id.
        items.append({"type": "function_call_output", "call_id": call.call_id, "output": output})
else:
    print("Stopped: reached the turn limit.")
