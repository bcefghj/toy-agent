"""FastAPI 主应用 — 提供 SSE 流式聊天接口和静态文件服务"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.schemas import ChatRequest
from app.agents.orchestrator import Orchestrator

app = FastAPI(title="AliGo 智能差旅助手", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = Orchestrator()

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


# ── API 路由 ──────────────────────────────────────────────────


@app.post("/api/chat")
async def chat(req: ChatRequest):
    """主聊天接口 — SSE 流式返回"""
    return StreamingResponse(
        orchestrator.process(req.message, req.session_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/sessions/{session_id}")
async def get_session(session_id: str):
    """获取会话信息"""
    session = orchestrator.sessions.get(session_id)
    if not session:
        return {"error": "session not found"}
    return {
        "session_id": session.session_id,
        "context": session.context.model_dump(),
        "message_count": len(session.messages),
    }


@app.post("/api/sessions")
async def create_session():
    """创建新会话"""
    session = orchestrator.get_or_create_session()
    return {"session_id": session.session_id}


# ── 静态文件 ──────────────────────────────────────────────────


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
