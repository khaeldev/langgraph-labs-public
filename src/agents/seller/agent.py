from langgraph.graph import StateGraph, MessagesState, START, END
from src.agents.seller.nodes.product_question.node import product_question
from src.agents.seller.nodes.initial_inquiry.node import initial_inquiry
from src.agents.seller.routes.intention import intention_router, intention_mapping
from src.agents.seller.nodes.intention_node.node import intention_node
from langgraph.graph.state import CompiledStateGraph


def compile_seller_agent(config: dict) -> CompiledStateGraph:

    checkpointer = config.get("checkpointer", None)
    print("**Compiling agent with checkpointer:", checkpointer)

    builder = StateGraph(MessagesState)

    builder.add_node("intention_node", intention_node)
    builder.add_node("initial_inquiry", initial_inquiry)
    builder.add_node("product_question", product_question)


    builder.add_edge(START, "intention_node")
    builder.add_conditional_edges(
        "intention_node",
        intention_router,
        intention_mapping,
    )

    builder.add_edge("initial_inquiry", END)

    agent = builder.compile(checkpointer=checkpointer)

    return agent