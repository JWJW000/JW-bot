"""请求/响应模型"""
from pydantic import BaseModel, Field
from typing import Optional


class Message(BaseModel):
    role: str  # "user" | "assistant" | "system"
    content: str


class ChatRequest(BaseModel):
    system_prompt: Optional[str] = None
    messages: list[Message] = Field(default_factory=list, description="多轮对话消息")


class ChatResponse(BaseModel):
    message: Message
    done: bool = True
