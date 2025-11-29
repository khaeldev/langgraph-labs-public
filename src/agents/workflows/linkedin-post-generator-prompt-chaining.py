# Generador de contenido en redes sociales (noticias - Linkedin - publicar)
# input: Tema de la noticia
# Paso1: Websearch
# Paso2: Generar Post
# Paso2: Generar imagen
# Paso3: Publicar en Linkedin

import os
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage, AIMessage, BaseMessage
from langgraph.prebuilt import create_react_agent
from langchain_tavily import TavilySearch
from langchain.chat_models import init_chat_model

from pydantic import BaseModel, Field
from src.prompts.workflows.prompt_chaining import post_generator_prompt
import fal_client

from typing import Any, Optional
from dotenv import load_dotenv
from src.prompts.workflows.prompt_chaining import tec_analist_prompt

load_dotenv()

class PostState(MessagesState):
  web_search_content: BaseMessage
  post_content: str
  post_message: str
  image_prompt: str
  url_image: str

def WebSearch(state: PostState):

    tavily_search_tool = TavilySearch(
        max_results=5,
        topic="general",
    )

    web_search_tool_is_called = False

    agent = create_react_agent(
        model="gpt-4.1-mini-2025-04-14",
        tools=[tavily_search_tool],
        prompt=tec_analist_prompt,
    )

    messages = state.get('messages')
    prompt = messages[0]

    if len(messages) > 0:
      prompt = messages[-1]
    print(messages)

    response = agent.invoke({
      "messages": [
        {
          "role": "user",
          "content": prompt.content
        }
      ]
    })
    
    print('response', response)
    msgs = response.get('messages')
    print("msgs", msgs)

    if not msgs:
      print('No messages')
      msgs = []

    for mensaje in msgs:
      if isinstance(mensaje, ToolMessage):
          print(f'"{mensaje}" es una instancia de AIMessage.')
          web_search_tool_is_called = True

    resp_last_message = list(msgs)[-1]
    print("resp_last_message", resp_last_message)

    if not isinstance(resp_last_message, ToolMessage) and web_search_tool_is_called is False:
      return {
        "messages": resp_last_message
      }
    
    return {
      "web_search_content": AIMessage(resp_last_message.content),
      "messages": AIMessage(resp_last_message.content)
    }


def GeneratePost(state: PostState):


  class GeneratePostOutput(BaseModel):
    """Generate post output structure"""
    post_message: str = Field(description="Content of linkedin post")
    image_prompt: str = Field(description="Prompt to generate a image for a linkedin post")

  model = init_chat_model(model="openai:gpt-5-nano-2025-08-07")

  model_with_tools = model.with_structured_output(GeneratePostOutput)

  post_content = state.get('web_search_content')
  prompt = [SystemMessage(content=post_generator_prompt)] + [HumanMessage(post_content.content)]

  print("GeneratePost prompt", prompt)
  response = model_with_tools.invoke(prompt)
  print("GeneratePostOutput", response)

  post_message = getattr(response, "post_message")
  image_prompt = getattr(response, "image_prompt")


  if image_prompt == "" and post_message != "":
    return {
      "messages": AIMessage(post_message),
      "post_message": post_message
    }

  if post_message == "":
    print("No data")
    return {
      "messages": AIMessage("No se pudo generar el post final")
    }

  return {
    "post_message": post_message,
    "image_prompt": image_prompt,
    "messages": [
      AIMessage(content=f"Post para Linkedin 🚀: \n {post_message}"),
      AIMessage(content=f"He generado el prompt para generar la imagen: \n {image_prompt}"),
    ]
  }

def GenerateImage(state: PostState):

  print(os.environ['FAL_KEY'])
  def on_queue_update(update):
    if isinstance(update, fal_client.InProgress):
        logs = getattr(update, "logs", None) or []
        for log in logs:
            if isinstance(log, dict) and "message" in log:
                print(log["message"])
            else:
                print(log)

  image_prompt = state.get('image_prompt')
  result = fal_client.subscribe(
      "fal-ai/nano-banana",
      arguments={
          "prompt": image_prompt,
          "num_images": 1,
          "aspect_ratio": "1:1"
      },
      with_logs=True,
      on_queue_update=on_queue_update,
  )
  print("result", result)

  url_image = result['images'][0]["url"]
  image_description = result['description']
  
  return {
    "url_image": url_image,
    "messages": AIMessage(content=f"Aquí tienes la imagen: {image_description} \n {url_image}")
  }

def should_generate_post(state: PostState):

  print("should_generate_post", state)
  web_search_content = state.get('web_search_content')

  if not web_search_content:
    print("END")
    return "END"
  
  print("generate_post", state)
  return "generate_post"


builder = StateGraph(PostState)

builder.add_node('web_search', WebSearch)
builder.add_node('generate_post', GeneratePost)
builder.add_node('generate_image', GenerateImage)

builder.add_edge(START, 'web_search')
builder.add_edge('generate_post', 'generate_image')
builder.add_edge('generate_image', END)

builder.add_conditional_edges(
  "web_search",
  should_generate_post,
  {
    "END": END,
    "generate_post": "generate_post"
  }
)

agent = builder.compile()