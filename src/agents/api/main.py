from typing import cast
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langchain_core.messages import HumanMessage, BaseMessage
from src.agents.real_agent_react import agent as real_agent_react
from langchain_core.runnables import RunnableConfig
from src.agents.api.db import lifespan
from src.agents.api.db import checkPointerDependency
from dotenv import load_dotenv
from langgraph.graph import MessagesState

load_dotenv()

app = FastAPI(lifespan=lifespan)


@app.get("/")
def hello():
    return {"message": "hello world"}


class ChatRequest(BaseModel):
    message: str


@app.post("/chat/{chat_id}")
def chat(chat_id: str, body: ChatRequest):

    human_message = HumanMessage(content=body.message)

    config: RunnableConfig = {
        "configurable": {
            "thread_id": chat_id
        }
    }
    response = real_agent_react.invoke(input={
        "messages": [human_message]
    }, config=config)
    print("Response from agent:", response)

    messages = response["messages"]
    return [m.text for m in messages]


@app.post("/chat/{chat_id}/stream")
async def seller_stream_chat(chat_id: str, message: ChatRequest, request: Request):
    human_message = HumanMessage(content=message.message)

    config: RunnableConfig = {
        "configurable": {
            "thread_id": chat_id
        }
    }
    agent = request.app.state.seller_agent
    if agent is None:
        raise RuntimeError("El agente no ha sido compilado. Revisa el lifespan.")

    async def generate_response():
        for message_chunk, metadata in agent.stream({"messages": [human_message]}, config=config, stream_mode="messages"):
            message_chunk = cast(BaseMessage, message_chunk)
            if message_chunk.content:
                yield f"data: {message_chunk.content}\n"

            print(str(message_chunk.content), end="|", flush=True)
            print(str(metadata), end="|", flush=True)

    return StreamingResponse(generate_response(), media_type="text/event-stream")

@app.post("/chat/seller/{chat_id}")
def seller(
    chat_id: str,
    body: ChatRequest, 
    request: Request,
    checkpointer=checkPointerDependency):
    print("Received seller chat request:", chat_id, body)
    
    agent = request.app.state.seller_agent
    if agent is None:
        raise RuntimeError("El agente no ha sido compilado. Revisa el lifespan.")

    human_message = HumanMessage(content=body.message)

    config: RunnableConfig = {
        "configurable": {
            "thread_id": chat_id
        }
    }
    state: MessagesState = {
        "messages": [human_message]
    }
    
    response = agent.invoke(input=state, config=config)
    print("Response from agent:", response)

    messages = response["messages"]
    return [m.text for m in messages]