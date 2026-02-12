"""Prompt 拼装：system + 长期记忆 + 最近 N 轮对话"""
from typing import Any

from config import DEFAULT_SYSTEM_PROMPT, MAX_RECENT_TURNS


def build_system_prompt(base_prompt: str, memory: dict[str, Any]) -> str:
    """拼装 system prompt：基础提示 + 用户长期记忆。"""
    mem = memory.get("profile", {})
    background = mem.get("background", "") or "（未填写）"
    prefs = mem.get("preferences", []) or []
    constraints = mem.get("constraints", []) or []
    memory_text = f"""
【用户长期记忆】
背景：{background}
偏好：{'；'.join(prefs) if prefs else '无'}
约束：{'；'.join(constraints) if constraints else '无'}
"""
    return (base_prompt or DEFAULT_SYSTEM_PROMPT).strip() + "\n" + memory_text.strip()


def build_messages(
    system_prompt: str,
    messages: list[dict],
    max_turns: int = MAX_RECENT_TURNS,
) -> list[dict]:
    """拼装完整 messages：system + 最近 N 轮对话。"""
    system_msg = {"role": "system", "content": system_prompt}
    recent = messages[-(max_turns * 2) :] if max_turns else messages  # 每轮 user+assistant
    return [system_msg] + [{"role": m["role"], "content": m["content"]} for m in recent]
