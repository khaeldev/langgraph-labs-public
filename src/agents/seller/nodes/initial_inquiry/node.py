
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
from src.agents.seller.state import SellerState
from src.agents.seller.nodes.initial_inquiry.prompts import initial_inquiry_prompt_template
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.runnables import RunnableConfig

def initial_inquiry(state: SellerState):
    """
    Nodo para manejar consultas iniciales de clientes en un ecommerce.
    """

    print("Initial Inquiry Node - state", state)
    messages = state.get("messages")
    last_message = messages[-1]
    print("initial_inquiry ::: Last message:", last_message.content)

    # Lógica para procesar la consulta inicial
    system_prompt = ChatPromptTemplate.from_template(initial_inquiry_prompt_template.template).invoke({
            "store_name": "Elegant Styles Boutique",
            "store_description": "elegant fashion for special events"
        }).to_string()
    print("initial_inquiry ::: System Prompt:", system_prompt)
    
    agent = create_agent(
        model="gpt-4",
        system_prompt=system_prompt,
        tools=[],
        checkpointer=InMemorySaver()
    )

    config: RunnableConfig = {
        "configurable": {
            "thread_id": "12345",
        }
    }
    response = agent.invoke({
        "messages": [msg for msg in messages]
    },
    config=config)

    ai_response = response['messages'][-1]
    print("initial_inquiry ::: Response:", response)

    return {
        "messages": ai_response
    }