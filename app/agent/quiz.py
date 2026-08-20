from langchain_core.messages import HumanMessage, SystemMessage

from app.agent.llm import llm
from app.agent.schemas import QuizResponse


quiz_llm = llm.with_structured_output(QuizResponse)


async def generate_quiz(
    message: str,
) -> QuizResponse:

    response = await quiz_llm.ainvoke(
        [
            SystemMessage(
                content=(
                    "You are an educational quiz generator. "
                    "Create a useful multiple-choice quiz from the user's "
                    "educational request. Each question must have exactly "
                    "4 options and one correct answer."
                )
            ),
            HumanMessage(content=message),
        ]
    )

    return response