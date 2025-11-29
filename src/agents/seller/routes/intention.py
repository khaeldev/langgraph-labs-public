# ---------------
# Conditional Edges
# ---------------
from typing import Hashable
from src.agents.seller.state import SellerState
from src.agents.seller.nodes.intention_node.node import intentions
from langgraph.graph import END

def intention_router(state: SellerState):
    user_intention: intentions = state.get("user_intention")
    print("Intention Router - user_intention", user_intention)

    if not user_intention:
        return "END"

    return user_intention

intention_mapping: dict[Hashable, str] = {
    "initial_inquiry": "initial_inquiry",
    "product_question": "product_question",
    # "general_faq": "general_faq",
    # "initiate_checkout": "initiate_checkout",
    # "escalate_to_human": "escalate_to_human",
    # "out_of_scope": "out_of_scope",
    "END": END,
}