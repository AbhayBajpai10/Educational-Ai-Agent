from pydantic import BaseModel
from typing import Any

class ChatRequest(BaseModel):
    message: str
    conversation_id: int | None = None


class ChatResponse(BaseModel):
    conversation_id: int
    type: str
    content: Any