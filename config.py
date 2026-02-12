"""应用配置"""
import os

# 模型提供方：
# - "ollama"（默认）：走本地/远程 Ollama /api/chat
# - "openai"：走 OpenAI / OpenRouter 等 OpenAI-兼容接口
MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "ollama").lower()

# Ollama 配置（MODEL_PROVIDER=ollama 时生效）
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

# OpenAI / OpenRouter 等兼容接口配置（MODEL_PROVIDER=openai 时生效）
# 对 OpenRouter，可示例设置：
#   OPENAI_BASE_URL=https://openrouter.ai/api/v1
#   OPENAI_MODEL=deepseek/deepseek-chat 或其它模型名
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

DEFAULT_SYSTEM_PROMPT = "你是一个冷静、直接的技术顾问。"
MEMORY_DIR = os.getenv("MEMORY_DIR", os.path.join(os.path.dirname(__file__), "memory"))
MAX_RECENT_TURNS = 20  # 最近 N 轮对话
