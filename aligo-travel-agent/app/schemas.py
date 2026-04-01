"""Pydantic 数据模型"""
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field


# ── 请求 / 响应 ──────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    session_id: str = ""


class SSEEvent(BaseModel):
    """前端 SSE 事件格式"""
    type: str  # thinking / text / plan / budget / error / done
    content: Any = ""


# ── 旅行上下文 ────────────────────────────────────────────────

class TravelContext(BaseModel):
    destination: str = ""
    start_date: str = ""
    end_date: str = ""
    days: int = 0
    people_count: int = 1
    budget: float = 0.0
    preferences: List[str] = Field(default_factory=list)
    purpose: str = "旅游"  # 旅游 / 出差


# ── 意图识别结果 ──────────────────────────────────────────────

class IntentResult(BaseModel):
    intent: str = "trip_plan"
    confidence: float = 0.9
    context_update: Dict = Field(default_factory=dict)
    missing_fields: List[str] = Field(default_factory=list)


# ── 会话 ─────────────────────────────────────────────────────

class Session(BaseModel):
    session_id: str
    messages: List[Dict] = Field(default_factory=list)
    context: TravelContext = Field(default_factory=TravelContext)
    plan: Optional[Dict] = None
