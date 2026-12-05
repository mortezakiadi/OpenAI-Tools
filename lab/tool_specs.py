"""Tool definitions for steps 2-6 and the evals. Open this file during steps 4 and 5.

The functions behind the tools never change. Only the names and descriptions do,
and that alone decides whether the model picks the right tool.
"""
from common import ORDER_ID, tool_spec
from orders import get_order_status, get_refund_status

# --- Step 4: vague. Two tools, same description. The model has to guess. ---------------
VAGUE_TOOLS = [
    tool_spec("lookup", "Gets order info.", {"order_id": ORDER_ID}),
    tool_spec("check", "Gets order info.", {"order_id": ORDER_ID}),
]
VAGUE_FUNCTIONS = {"lookup": get_order_status, "check": get_refund_status}

# --- Step 5: clear. Says what the tool does, when to use it, and when not to. --------------
SHIPPING_TOOL = tool_spec(
    "orders_get_shipping_status",
    "Look up the shipping status of one order by its order ID. "
    "Use this when the user asks where an order is or when it will arrive. "
    "Do not use it for refunds: it returns shipping status and arrival day only.",
    {"order_id": ORDER_ID},
)
REFUND_TOOL = tool_spec(
    "orders_get_refund_status",
    "Look up whether a refund was issued for one order, and for how much. "
    "Use this when the user asks about a refund or money back. "
    "Do not use it for shipping questions: it returns refund information only.",
    {"order_id": ORDER_ID},
)
CLEAR_TOOLS = [SHIPPING_TOOL, REFUND_TOOL]
CLEAR_FUNCTIONS = {
    "orders_get_shipping_status": get_order_status,
    "orders_get_refund_status": get_refund_status,
}
