from langchain_core.messages import HumanMessage, AIMessage
from app.agent.llm import llm
from app.agent.prompts import educational_prompt, rag_prompt
from app.agent.classifier import extract_text

class EducationalAgent:
    async def generate_response(
        self,
        history: list,
        user_message: str,
    ) -> str:
        messages = []
        
        for message in history:
            if message.role == "user":
                messages.append(
                    HumanMessage(content=message.content)
                )

            elif message.role == "assistant":
                messages.append(
                    AIMessage(content=message.content)
                )
        
        messages.append(HumanMessage(content=user_message))
        prompt = educational_prompt.invoke(
            {
                "messages": messages,
            }
        )
        response = await llm.ainvoke(prompt)
        # Normalize LangChain/provider content to a string
        if isinstance(response.content, str):
            return response.content

        if isinstance(response.content, list):
            return "".join(
                item.get("text", "")
                for item in response.content
                if isinstance(item, dict) and item.get("type") == "text"
            )

        return str(response.content)
    
    
    
    
    async def generate_rag_response(
    self,
    history: list,
    user_message: str,
    context: list[str],
    ) -> str:

        messages = []

        for message in history:
            if message.role == "user":
                messages.append(
                    HumanMessage(content=message.content)
                )

            elif message.role == "assistant":
                messages.append(
                    AIMessage(content=message.content)
                )

        messages.append(
            HumanMessage(content=user_message)
        )

        prompt = rag_prompt.invoke(
            {
                "context": "\n\n".join(context),
                "messages": messages,
            }
        )

        response = await llm.ainvoke(prompt)

        return extract_text(response.content)
    
educational_agent = EducationalAgent()
    

        