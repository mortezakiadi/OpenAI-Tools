"""Step 5: same loop, same functions. Only the names and descriptions change."""
from agent_loop import run_agent
from tool_specs import CLEAR_FUNCTIONS, CLEAR_TOOLS

for tool in CLEAR_TOOLS:
    print(f"tool {tool['name']!r}: {tool['description']}\n")

for question in ["Where is my order A-1042?", "Has my refund for order A-0977 gone through?"]:
    print(f"\n=== {question}")
    print(run_agent(question, CLEAR_TOOLS, CLEAR_FUNCTIONS).answer)
