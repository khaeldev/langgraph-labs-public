
from typing import Optional
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain.chat_models import init_chat_model


class State(MessagesState):
  user_name: Optional[str]

def AgentNode(state: State):

  chat_model = init_chat_model(
    model='openai:gpt-4.1-mini-2025-04-14',
    temperature=0.1
  ) 

  prompt = ''

  messages = state.get('messages')
  last_message = messages[-1]

  prompt = str(last_message.content)

  user_name = state.get('user_name')

  if user_name is not None:
    prompt = prompt + 'user_name: ' + user_name

  response = chat_model.invoke(
    prompt
  )

  return {
    "messages": response
  }

builder = StateGraph(State)

builder.add_node('agent', AgentNode)

builder.add_edge(START, "agent")
builder.add_edge("agent", END)

agent = builder.compile() 