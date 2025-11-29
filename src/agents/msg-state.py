
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict, Annotated

def reducer(list1: list, list2: list) -> list:
  print(list1, list2, list1+list2)
  return list1 + list2

class MessageState(TypedDict):
    messages: Annotated[list[str], reducer]

# NODES
def AgentNode(state: MessageState):

  return {
    "messages": ["AgentNode1"]
  }

def AgentNode2(state: MessageState):

  print("In AgentNode2" ,state.get('messages'))
  return {
    "messages": ["AgentNode2"]
  }


builder = StateGraph(MessageState)

builder.add_node("agent", AgentNode)
builder.add_node("agent2", AgentNode2)

builder.add_edge(START, "agent")
builder.add_edge("agent", "agent2")
builder.add_edge("agent2", END)

agent = builder.compile()
