"""Step 6: context and memory. Each call starts from nothing unless you carry the context forward.

Three ways to handle a follow-up question, and what each one costs.
"""
from common import get_client, get_model, trace

client, model = get_client(), get_model()
first = client.responses.create(model=model, input="My order is A-1042. Remember it for me.")
FOLLOW_UP = "Which order did I just tell you about?"

# A. No memory: a fresh call knows nothing about the first one.
fresh = client.responses.create(model=model, input=FOLLOW_UP)
trace("A. stateless:", fresh.output_text)

# B. You carry the history: you decide what goes in, so you can trim or summarise it.
history = [{"role": "user", "content": "My order is A-1042. Remember it for me."},
           *first.output,
           {"role": "user", "content": FOLLOW_UP}]
manual = client.responses.create(model=model, input=history)
trace("B. history you send:", manual.output_text)

# C. The API carries it: previous_response_id points at a stored response.
#    Convenient, but it depends on storing responses: check that fits your data-retention rules.
chained = client.responses.create(model=model, input=FOLLOW_UP, previous_response_id=first.id)
trace("C. previous_response_id:", chained.output_text)

# Context is not free: every remembered turn is input you pay for on every call.
for label, response in [("A", fresh), ("B", manual), ("C", chained)]:
    trace(f"{label} input tokens:", response.usage.input_tokens)
