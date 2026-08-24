from typing import TypedDict
from dataclasses import dataclass
import json
from sqlalchemy.ext.asyncio import AsyncSession
from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime
from app.rag.retriever import retrieve_chunks
from app.agent.service import educational_agent
from app.agent.router import route_request
from app.agent.quiz import generate_quiz
from app.agent.calculator import calculate
@dataclass
class ChatContext:
    db: AsyncSession

class ChatState(TypedDict):
    user_message: str
    is_educational: bool | None
    response:  str | None
    response_type: str | None
    history: list
    intent: str | None
    retrieved_context: list[str]

from app.agent.router import route_request


async def route_node(state: ChatState):
    decision = await route_request(
        state["user_message"]
    )

    return {
        "is_educational": decision.educational,
        "intent": decision.intent,
    }


async def educational_node(state: ChatState):
    response = await educational_agent.generate_response(
        history=state["history"],
        user_message=state["user_message"],
    )

    return {
        "response": response,
        "response_type": "text",
    }


async def reject_node(state: ChatState):
    return {
        "response": "I can only help with educational questions."
    }

    
async def quiz_node(state: ChatState):
    quiz = await generate_quiz(state["user_message"])
    return {"response": json.dumps(quiz.model_dump(), ensure_ascii=False), "response_type": "quiz", "sources": None,
}
 
async def calculator_node(state: ChatState):
    response = await calculate(
        state["user_message"]
    )

    return {
        "response": response,
        "response_type": "text",
    }
    
    

from langgraph.runtime import Runtime

from app.rag.retriever import retrieve_chunks


async def rag_node(
    state: ChatState,
    runtime: Runtime[ChatContext],
):
    chunks = await retrieve_chunks(
        db=runtime.context.db,
        query=state["user_message"],
        limit=5,
    )

    context = [
        chunk.content
        for chunk in chunks
    ]

    response = await educational_agent.generate_rag_response(
        history=state["history"],
        user_message=state["user_message"],
        context=context,
    )

    return {
        "retrieved_context": context,
        "response": response,
        "response_type": "text",
    }
    
def route_after_classification(state: ChatState):
    if state["is_educational"]:
        return "educational"

    return "reject"

def route_by_intent(state: ChatState):
    return state["intent"]


def route_request_node(state: ChatState):
    if not state["is_educational"]:
        return "reject"

    return state["intent"]

builder = StateGraph(
    ChatState,
    context_schema=ChatContext,
)

builder.add_node("route", route_node)
builder.add_node("educational", educational_node)
builder.add_node("rag", rag_node)
builder.add_node("reject", reject_node)
builder.add_node("quiz", quiz_node)
builder.add_node("calculator", calculator_node)
builder.add_edge(
    START,
    "route",
)

builder.add_conditional_edges(
    "route",
    route_request_node,
    {
        "normal": "educational",
        "rag": "rag",
        "quiz": "quiz",
        "calculator": "calculator",
        "reject": "reject",
    },
)

builder.add_edge("educational", END)
builder.add_edge("rag", END)
builder.add_edge("quiz", END)
builder.add_edge("calculator", END)
builder.add_edge("reject", END)

chat_graph = builder.compile()
# Builder se hum graph define kar rahe the.

# Compile karke LangGraph us definition ko executable graph bana deta hai.