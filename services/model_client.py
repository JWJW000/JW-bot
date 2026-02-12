"""统一的模型客户端：支持 Ollama 与 OpenAI/OpenRouter 风格接口"""
from __future__ import annotations

import json
from typing import Iterator

import httpx

from config import (
    MODEL_PROVIDER,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OPENAI_BASE_URL,
    OPENAI_API_KEY,
    OPENAI_MODEL,
)


# ---------------- Ollama 实现 ----------------

def _chat_ollama(messages: list[dict[str, str]], model: str | None = None) -> str:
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
    return (msg.get("content") or "").strip()


def _chat_stream_ollama(
    messages: list[dict[str, str]], model: str | None = None
) -> Iterator[str]:
    """直接透传 Ollama 的流式增量。"""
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


# ---------------- OpenAI / OpenRouter 实现 ----------------

def _chat_openai(messages: list[dict[str, str]], model: str | None = None) -> str:
    """调用 OpenAI / OpenRouter / 兼容接口的 /chat/completions。"""
    url = f"{OPENAI_BASE_URL.rstrip('/')}/chat/completions"
    headers = {
        "Content-Type": "application/json",
    }
    if OPENAI_API_KEY:
        headers["Authorization"] = f"Bearer {OPENAI_API_KEY}"

    payload = {
        "model": model or OPENAI_MODEL,
        "messages": messages,
        "stream": False,
    }
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    choices = data.get("choices") or []
    if not choices:
        return ""
    msg = choices[0].get("message") or {}
    return (msg.get("content") or "").strip()


# ---------------- 对外统一接口 ----------------

def chat(messages: list[dict[str, str]], model: str | None = None) -> str:
    """根据 MODEL_PROVIDER 调用对应后端，返回完整回复。"""
    provider = MODEL_PROVIDER
    if provider == "openai":
        return _chat_openai(messages, model=model)
    # 默认走 Ollama
    return _chat_ollama(messages, model=model)


def chat_stream(
    messages: list[dict[str, str]], model: str | None = None
) -> Iterator[str]:
    """统一流式接口：

    - MODEL_PROVIDER=ollama：真实透传 Ollama 的流式增量
    - 其它（例如 openai/OpenRouter）：先拿完整回复，再在本服务内切片模拟流式
    """
    provider = MODEL_PROVIDER
    if provider == "ollama":
        yield from _chat_stream_ollama(messages, model=model)
        return

    # 非 Ollama：使用非流式接口获取完整文本，然后切片向前端渐进输出
    full = chat(messages, model=model)
    if not full:
        return
    chunk_size = 80
    for i in range(0, len(full), chunk_size):
        yield full[i : i + chunk_size]

