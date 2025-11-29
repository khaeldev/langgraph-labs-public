from langgraph.graph import StateGraph, MessagesState, START, END
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, ToolMessage
from langchain_core.tools import tool
import json

# ---------------
#      TOOLS
# ---------------
@tool
def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"

tools = [get_weather]


def AgentNode (state: MessagesState):

  client = init_chat_model(
    model="openai:gpt-5-nano-2025-08-07",
  ).bind_tools(
    tools=tools
  )

  system_message = SystemMessage(
    content="""
      Eres un asistente de ia generativa, tu objetivo es ayudar al usuario
      tienes a tu disposicion herramientas(tools) que debes usar para brindar
      mejores respuestas especificas.
    """
  )

  messages = state.get('messages')
  last_message = messages[-1]
  [ print(m.pretty_print()) for m in messages ]

  prompt = [system_message] + messages

  response = client.invoke(prompt)

  print(response)
  print(response.to_json)

  return {
    "messages": response
  }



tools_by_name = {tool.name: tool for tool in tools}

def ToolNode(state: MessagesState):
    outputs = []

    for tool_call in getattr(state["messages"][-1], "tool_calls"):
        tool_result = tools_by_name[tool_call.get('name')].invoke(tool_call["args"])
        outputs.append(
            ToolMessage(
                content=json.dumps(tool_result),
                name=tool_call["name"],
                tool_call_id=tool_call["id"],
            )
        )
    
    return {
      "messages": outputs
    }



# ---------------
# Conditional Edges
# ---------------
def should_continue(state: MessagesState):
    last_message = state.get("messages")[-1]
    
    # If there is no function call, then we finish
    if not hasattr(last_message, "tool_calls") or not getattr(last_message, "tool_calls"):
        return "END"
    # Otherwise if there is, we CONTINUE
    else:
        tool_calls = getattr(last_message, 'tool_calls')
        print('tool_calls', tool_calls)
        return "CONTINUE"



builder = StateGraph(MessagesState)

builder.add_node("agent", AgentNode)
builder.add_node("tool_node", ToolNode)

builder.add_edge(START, "agent")

builder.add_conditional_edges(
    # First, we define the start node. We use `agent`.
    # This means these are the edges taken after the `agent` node is called.
    "agent",
    # Next, we pass in the function that will determine which node is called next.
    should_continue,
    # Finally we pass in a mapping.
    # The keys are strings, and the values are other nodes.
    # END is a special node marking that the graph should finish.
    # What will happen is we will call `should_continue`, and then the output of that
    # will be matched against the keys in this mapping.
    # Based on which one it matches, that node will then be called.
    {
        # If `tools`, then we call the tool node.
        "CONTINUE": "tool_node",
        # Otherwise we finish.
        "END": END,
    },
)
builder.add_edge('tool_node', "agent")

agent = builder.compile()