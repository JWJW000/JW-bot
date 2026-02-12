"""Ollama API 调用"""
import json
import httpx
from typing import Iterator

from config import OLLAMA_BASE_URL, OLLAMA_MODEL


def chat(messages: list[dict[str, str]], model: str | None = None) -> str:
    """调用 Ollama /api/chat，返回 assistant 的 content。"""
    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat"
    payload = {
        "model": model or OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
    }
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
    msg = data.get("message") or {}
    return msg.get("content", "").strip()


def chat_stream(
    messages: list[dict[str, str]], model: str | None = None
) -> Iterator[str]:
    """流式调用 Ollama /api/chat，逐个 yield content 增量。"""
    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat"
    payload = {
        "model": model or OLLAMA_MODEL,
        "messages": messages,
        "stream": True,
    }
    with httpx.Client(timeout=120.0) as client:
        with client.stream("POST", url, json=payload) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    msg = data.get("message") or {}
                    part = msg.get("content") or ""
                    if part:
                        yield part
                except json.JSONDecodeError:
                    continue
