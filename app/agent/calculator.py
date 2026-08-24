from langchain_core.messages import HumanMessage, SystemMessage

from app.agent.llm import llm
from app.agent.tools import calculator
from app.agent.utils import extract_text


calculator_llm = llm.bind_tools([calculator])


async def calculate(message: str) -> str:
    response = await calculator_llm.ainvoke(
        [
            SystemMessage(
                content=(
                    "You are an educational mathematics assistant. "
                    "Use the calculator tool for arithmetic instead of "
                    "doing the arithmetic yourself."
                )
            ),
            HumanMessage(content=message),
        ]
    )

    if not response.tool_calls:
        return extract_text(response.content)

    tool_call = response.tool_calls[0]

    if tool_call["name"] != "calculator":
        return "Unable to perform the calculation."

    tool_result = calculator.invoke(tool_call["args"])

    final_response = await calculator_llm.ainvoke(
        [
            SystemMessage(
                content="Explain the calculation clearly using the tool result."
            ),
            HumanMessage(content=message),
            response,
            HumanMessage(content=f"Calculator result: {tool_result}"),
        ]
    )

    return extract_text(final_response.content)