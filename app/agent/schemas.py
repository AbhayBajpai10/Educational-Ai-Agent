from typing import Literal

from pydantic import BaseModel


class RouteDecision(BaseModel):
    educational: bool
    intent: Literal["normal", "rag", "quiz", "calculator", "none"]


class QuizQuestion(BaseModel):
    question: str
    options: list[str]
    answer: str
    explanation: str


class QuizResponse(BaseModel):
    topic: str
    questions: list[QuizQuestion]