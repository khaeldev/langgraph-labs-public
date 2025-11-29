from langgraph.graph import MessagesState
from src.agents.seller.nodes.intention_node.interface import intentions

class SellerState(MessagesState):
  user_intention: intentions
