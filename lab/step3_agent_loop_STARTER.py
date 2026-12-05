"""Step 3 STARTER: open this file during the session and type the loop live.

Stuck? The finished version is step3_agent_loop.py.
"""
import json

from common import get_client, get_model, trace
from orders import get_order_status
from tool_specs import SHIPPING_TOOL

client, model = get_client(), get_model()
tools = [SHIPPING_TOOL]
TOOL_FUNCTIONS = {"orders_get_shipping_status": get_order_status}

items = [{"role": "user", "content": "Where is my order A-1042?"}]

# TODO (live): write the agent loop here.
#
# An agent loop has five ingredients. Type one chunk under each mission.
#
# Ask -> Remember -> Stop? -> Run -> Report back -> (repeat)

# 1. LIMIT: mission = never loop forever.
#    A turn cap protects your time and your money. In production, add a time or cost budget too.


    # 2. ASK AND REMEMBER: mission = call the model with the tools, then keep what it returned.
    #    client.responses.create(model=..., input=items, tools=tools)
    #    The API is stateless. If the model's function_call isn't in `items`,
    #    the result we send back has nothing to answer. (The line people forget.)


    # 3. STOP CHECK: mission = know when the model is done.
    #    Look for items with type "function_call" in response.output. None left means
    #    the answer is ready in response.output_text.


    # 4. RUN THE TOOLS: mission = do what the model asked, safely.
    #    The model can ask for several tools in one turn, so loop over the calls.
    #    call.arguments is a JSON string: json.loads it.
    #    TOOL_FUNCTIONS is an allow-list: the model can only trigger functions we chose to expose.
    #    The model never runs anything itself. Our code does.


            # 5. REPORT BACK: mission = give each result to the model, matched to its request.
            #    Append {"type": "function_call_output", "call_id": call.call_id, "output": ...}
