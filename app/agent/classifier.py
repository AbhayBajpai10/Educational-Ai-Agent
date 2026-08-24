from langchain_core.messages import HumanMessage, SystemMessage
from app.agent.llm import llm
from app.agent.prompts import classifier_prompt, langgraph_prompt
# THIS FILE NOT IN USE
def extract_text(content) -> str:
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict) and item.get("type") == "text"
        )

    return str(content)


class EducationalClassifier:

    async def classify(self, message: str) -> bool:
        prompt = classifier_prompt.invoke(
            {
                "message": message,
            }
        )
        response = await llm.ainvoke(prompt)
        content = extract_text(response.content)
        return content.strip().upper() == "YES"
    
educational_classifier = EducationalClassifier()


class IntentClassifier:

    async def classify(self, message: str) -> str:
        prompt = langgraph_prompt.invoke(
            {"message": message}
        )
        response = await llm.ainvoke(prompt)
        content = extract_text(response.content)
        return content.strip().lower()

intent_classifier = IntentClassifier()