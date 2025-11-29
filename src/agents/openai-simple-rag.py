from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, MessagesState, START, END

def FileSearch (state: MessagesState):
    vector_stores_ids = [
      "vs_68eef08c11c48191811ff042e575572c"
    ]

    file_search_tool = {
      "type": "file_search",
      "vector_store_ids": vector_stores_ids
    }


    llm = init_chat_model(
      model="openai:gpt-4.1-mini-2025-04-14"
    )

    llm_with_tools = llm.bind_tools([file_search_tool])

    input_search = state.get('messages')[-1]
    response = llm_with_tools.invoke(input_search.content)

    return {
      "messages": response
    }

builder = StateGraph(MessagesState)

builder.add_node("file_search", FileSearch)

builder.add_edge(START, "file_search")
builder.add_edge("file_search", END)

agent = builder.compile()