# JW-bot Chat Service

本地部署 / 远程调用大模型的纯对话服务：自定义 system prompt、多轮对话、摘要式长期记忆。

## 依赖

- Python 3.10+
- （可选）本地 [Ollama](https://ollama.ai) + `qwen2.5:7b`
- 或任意 **OpenAI/OpenRouter 兼容**的 Chat API

## 安装与运行

```bash
cd chat-service
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

浏览器打开：**http://localhost:8000**

## 环境变量（模型调用配置）

### 1）使用本地 / 远程 Ollama（默认）

```bash
MODEL_PROVIDER=ollama           # 默认就是 ollama，可不配
OLLAMA_BASE_URL=http://host:11434
OLLAMA_MODEL=qwen2.5:7b
```

| 变量 | 说明 | 默认 |
|------|------|------|
| `MODEL_PROVIDER` | 模型提供方：`ollama` / `openai` | `ollama` |
| `OLLAMA_BASE_URL` | Ollama 服务地址 | `http://localhost:11434` |
| `OLLAMA_MODEL` | Ollama 模型名 | `qwen2.5:7b` |

### 2）使用 OpenRouter / 其它 OpenAI 兼容接口

```bash
MODEL_PROVIDER=openai
OPENAI_BASE_URL=https://openrouter.ai/api/v1
OPENAI_API_KEY=sk-xxx               # 你的 OpenRouter Key
OPENAI_MODEL=deepseek/deepseek-chat # 或其它模型名
```

| 变量 | 说明 | 默认 |
|------|------|------|
| `OPENAI_BASE_URL` | OpenAI/OpenRouter API 根地址 | `https://openrouter.ai/api/v1` |
| `OPENAI_API_KEY` | API Key（放在 Authorization: Bearer） | 空 |
| `OPENAI_MODEL` | 模型名 | `gpt-4.1-mini` |
| `MEMORY_DIR` | 记忆文件目录 | `chat-service/memory` |

## API

- `POST /api/chat`：多轮对话，见 `/docs`
- `GET /health`：健康检查

前端支持自定义系统提示词（右上角齿轮），长期记忆通过对话中的「我是…」「我习惯…」等表述自动写入。

## Docker 打包与部署

在 `chat-service` 目录下已提供 `Dockerfile`：

```bash
cd chat-service

# 构建镜像
docker build -t jw-bot-chat .

# 示例 1：使用本地/远程 Ollama
docker run -d --name jw-bot-ollama \\
  -p 8000:8000 \\
  -e MODEL_PROVIDER=ollama \\
  -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \\
  -e OLLAMA_MODEL=qwen2.5:7b \\
  jw-bot-chat

# 示例 2：使用 OpenRouter
docker run -d --name jw-bot-openrouter \\
  -p 8000:8000 \\
  -e MODEL_PROVIDER=openai \\
  -e OPENAI_BASE_URL=https://openrouter.ai/api/v1 \\
  -e OPENAI_API_KEY=sk-xxx \\
  -e OPENAI_MODEL=deepseek/deepseek-chat \\
  jw-bot-chat
```
