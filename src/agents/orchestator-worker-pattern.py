
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.types import Send

class State(MessagesState):
  worker_nodes: list[str]

def orchestrator(state: State):
    return {
      "messages": "orchestrator",
      "worker_nodes": ["node_2", "node_3"]
    }
def node_2(state: State):
    return {
      "messages": "node_2"
    }
def node_3(state: State):
    return {
      "messages": "node_3"
    }
def node_4(state: State):
    return {
      "messages": "node_4"
    }
def aggregator(state: State):
    return {
      "messages": "aggregator"
    }

def define_workers(state: State):
    worker_nodes = state.get("worker_nodes")

    return [Send(node=node, arg={}) for node in worker_nodes]


builder = StateGraph(State)

builder.add_node("orchestrator", orchestrator)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)
builder.add_node("node_4", node_4)
builder.add_node("aggregator", aggregator)

builder.add_edge(START, "orchestrator")

builder.add_conditional_edges(
  "orchestrator", 
  define_workers, 
  ["node_2", "node_3", "node_4"])
# builder.add_edge("node_1", "node_2")
# builder.add_edge("node_1", "node_3")
# builder.add_edge("node_1", "node_4")

builder.add_edge("node_2", "aggregator")
builder.add_edge("node_3", "aggregator")
builder.add_edge("node_4", "aggregator")

builder.add_edge("aggregator", END)

agent = builder.compile()