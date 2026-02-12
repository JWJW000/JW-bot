"""FastAPI 入口：Chat API + 静态前端"""
import json
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse

from schemas import ChatRequest, ChatResponse, Message
from services.chat_service import chat as chat_service_chat, chat_stream as chat_service_chat_stream

app = FastAPI(title="JW-bot Chat API", version="1.0.0")

# 静态前端（若存在）
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
async def index():
    """返回前端页面。"""
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.isfile(index_path):
        return FileResponse(index_path)
    return {"message": "JW-bot API", "docs": "/docs"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """多轮对话，支持自定义 system_prompt 与长期记忆。"""
    messages = [{"role": m.role, "content": m.content} for m in req.messages]
    content = chat_service_chat(
        messages=messages,
        system_prompt=req.system_prompt,
        user_id="default",
    )
    return ChatResponse(
        message=Message(role="assistant", content=content),
        done=True,
    )


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest):
    """流式多轮对话：返回 NDJSON 流，每行 {"content": "delta"} 或 {"done": true}。"""
    messages = [{"role": m.role, "content": m.content} for m in req.messages]

    def gen():
        for chunk in chat_service_chat_stream(
            messages=messages,
            system_prompt=req.system_prompt,
            user_id="default",
        ):
            yield json.dumps(chunk, ensure_ascii=False) + "\n"

    return StreamingResponse(
        gen(),
        media_type="application/x-ndjson; charset=utf-8",
    )


@app.get("/health")
async def health():
    return {"status": "ok"}
