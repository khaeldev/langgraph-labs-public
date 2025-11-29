from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
from pydantic import BaseModel, Field
from src.agents.seller.state import SellerState
from src.agents.seller.nodes.intention_node.interface import intentions
from src.agents.seller.nodes.intention_node.prompts import intention_system_prompt

class MessageIntention():
    """
        Router para dirigir la consulta de un usuario al especialista correcto en un ecommerce.
    """
    user_intention: intentions = Field(
        description="La categoría que mejor describe la consulta del usuario."
    )


def intention_node(state: SellerState):
    """
        This node analyze the user intention to enroute a node
    """

    model = init_chat_model(model="openai:gpt-5-nano-2025-08-07")

    model_with_tools = model.with_structured_output(MessageIntention)

    messages = state.get('messages')
    prompt = messages

    response = model_with_tools.invoke(
        [SystemMessage(content=intention_system_prompt)] + prompt)
    print("IntentionNode response", response, type(response))

    user_intention = dict(response).get("user_intention", None)

    return {
        "user_intention": user_intention
    }