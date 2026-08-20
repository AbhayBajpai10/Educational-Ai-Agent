from app.agent.llm import llm
from app.agent.schemas import RouteDecision
from langchain_core.messages import HumanMessage, SystemMessage


router_llm = llm.with_structured_output(RouteDecision)


async def route_request(message: str) -> RouteDecision:
    response = await router_llm.ainvoke(
        [
            SystemMessage(
                content=(
                    "Classify the user's request.\n\n"
                    "educational=true if the request is about learning, "
                    "academics, programming, science, mathematics, "
                    "technology, or study.\n\n"
                    "If educational=true, choose one intent:\n"
                    "normal, rag, quiz, calculator.\n\n"
                    "If educational=false, use intent='none'."
                )
            ),
            HumanMessage(content=message),
        ]
    )

    return response