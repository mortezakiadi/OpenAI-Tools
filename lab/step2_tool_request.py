"""Step 2: offer one tool. The model does not run it. It returns a request for our code to run."""
from common import get_client, get_model, trace
from tool_specs import SHIPPING_TOOL

response = get_client().responses.create(
    model=get_model(),
    input="Where is my order A-1042?",
    tools=[SHIPPING_TOOL],
)

for item in response.output:
    trace("output item:", item.type)
    if item.type == "function_call":
        trace("  name:", item.name)
        trace("  arguments:", item.arguments)   # a JSON string that matches the strict schema
        trace("  call_id:", item.call_id)       # our result must carry this id back

print("\nNo answer yet: the model is waiting for us to run the tool and send back the result.")
