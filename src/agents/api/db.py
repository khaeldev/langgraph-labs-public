# db.py
from contextlib import asynccontextmanager
from typing import Annotated
from agents.seller.agent import compile_seller_agent
from fastapi import FastAPI, Request
from fastapi import Depends
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph.state import CompiledStateGraph

db_url: str = "postgresql://user:password@127.0.0.1:5432/mydatabase"

@asynccontextmanager
async def lifespan(app: FastAPI):


    with PostgresSaver.from_conn_string(db_url) as checkpointer:
        print("Iniciando checkpointer...")
        checkpointer.setup()
        app.state.checkpointer = checkpointer
        app.state.seller_agent = compile_seller_agent({
            "checkpointer": checkpointer
        })  
        yield

def get_checkpointer(request: Request):
    if not hasattr(request.app.state, "checkpointer"):
        raise RuntimeError("checkpointer no inicializado")
    return request.app.state.checkpointer

checkPointerDependency = Annotated[PostgresSaver, Depends(get_checkpointer)]