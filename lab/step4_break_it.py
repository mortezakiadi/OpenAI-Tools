"""Step 4: two tools with vague names and identical descriptions. Ask the room to predict first.

Run it two or three times: the wrong answers move around. Step 11 measures how often.
"""
from agent_loop import run_agent
from tool_specs import VAGUE_FUNCTIONS, VAGUE_TOOLS

for tool in VAGUE_TOOLS:
    print(f"tool {tool['name']!r}: {tool['description']}")

for question in ["Where is my order A-1042?", "Has my refund for order A-0977 gone through?"]:
    print(f"\n=== {question}")
    print(run_agent(question, VAGUE_TOOLS, VAGUE_FUNCTIONS).answer)
