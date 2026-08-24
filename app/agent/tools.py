from langchain_core.tools import tool
from simpleeval import simple_eval

# normal python function ko langchain tool bana do
@tool
def calculator(expression: str) -> str:
    """Evaluate a basic mathematical expression."""
    try:
        result = simple_eval(expression)
        return str(result)
    except Exception:
        return "Invalid mathematical expression."