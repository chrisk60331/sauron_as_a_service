"""Pydantic models for Sauron as a Service API."""
from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    max_new_tokens: int = 256
    temperature: float = 0.7


class ChatResponse(BaseModel):
    response: str


class HealthResponse(BaseModel):
    status: str

