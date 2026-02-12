"""聊天业务流程：拼装 Prompt、调模型、可选更新记忆"""
from typing import Any, Iterator

from config import MEMORY_DIR
from prompt_builder import build_system_prompt, build_messages
from memory.memory_manager import (
    load_memory,
    save_memory,
    should_update_memory,
    extract_memory_simple,
    update_memory,
)
from services.model_client import chat as model_chat, chat_stream as model_chat_stream


def chat(
    messages: list[dict],
    system_prompt: str | None = None,
    user_id: str = "default",
) -> str:
    """
    1. 读长期记忆
    2. 拼 system + memory + messages
    3. 调模型
    4. 若最后一条是用户消息且可能含记忆，则抽取并更新记忆
    5. 返回 assistant 回复
    """
    memory = load_memory(user_id=user_id, memory_dir=MEMORY_DIR)
    base = system_prompt or ""
    system = build_system_prompt(base, memory)
    full_messages = build_messages(system, messages)
    reply = model_chat(full_messages)
    last_user = next((m for m in reversed(messages) if m.get("role") == "user"), None)
    if last_user and should_update_memory(last_user.get("content", "")):
        new_data = extract_memory_simple(last_user["content"])
        if new_data:
            memory = update_memory(memory, new_data)
            save_memory(memory, memory_dir=MEMORY_DIR)
    return reply


def chat_stream(
    messages: list[dict],
    system_prompt: str | None = None,
    user_id: str = "default",
) -> Iterator[dict]:
    """
    流式对话：逐个 yield {"content": "delta"}，最后 yield {"done": true}。
    在结束前会做与 chat() 相同的记忆更新。
    """
    memory = load_memory(user_id=user_id, memory_dir=MEMORY_DIR)
    base = system_prompt or ""
    system = build_system_prompt(base, memory)
    full_messages = build_messages(system, messages)
    full_reply: list[str] = []
    for delta in model_chat_stream(full_messages):
        full_reply.append(delta)
        yield {"content": delta}
    full_text = "".join(full_reply)
    last_user = next((m for m in reversed(messages) if m.get("role") == "user"), None)
    if last_user and should_update_memory(last_user.get("content", "")):
        new_data = extract_memory_simple(last_user["content"])
        if new_data:
            memory = update_memory(memory, new_data)
            save_memory(memory, memory_dir=MEMORY_DIR)
    yield {"done": True}
