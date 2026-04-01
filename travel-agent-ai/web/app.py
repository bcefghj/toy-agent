"""
Travel Agent AI — FastAPI Web interface with streaming support.
"""
import json
import uuid
import logging
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel

from config import WEB_CONFIG
from context.memory_manager import MemoryManager
from agents.intention_agent import IntentionAgent
from agents.orchestration_agent import OrchestrationAgent
from agents.event_collection_agent import EventCollectionAgent
from agents.preference_agent import PreferenceAgent
from agents.itinerary_agent import ItineraryPlanningAgent
from agents.info_query_agent import InformationQueryAgent
from agents.rag_agent import RAGKnowledgeAgent
from agents.memory_query_agent import MemoryQueryAgent
from utils.llm_client import health_check
from utils.resilience import retry_with_backoff
from config import RESILIENCE_CONFIG

logger = logging.getLogger(__name__)

app = FastAPI(title="Travel Agent AI", version="1.0.0")

# In-memory session store (production: Redis)
sessions: dict = {}


class ChatRequest(BaseModel):
    message: str
    user_id: str = "default_user"
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    intention: dict
    results: list
    status: str


def _get_or_create_session(user_id: str, session_id: Optional[str] = None):
    sid = session_id or str(uuid.uuid4())[:8]
    key = f"{user_id}:{sid}"
    if key not in sessions:
        memory = MemoryManager(user_id, sid)
        rag = RAGKnowledgeAgent()
        registry = {
            "event_collection": EventCollectionAgent(),
            "preference": PreferenceAgent(memory_manager=memory),
            "itinerary_planning": ItineraryPlanningAgent(),
            "information_query": InformationQueryAgent(),
            "rag_knowledge": rag,
            "memory_query": MemoryQueryAgent(memory_manager=memory),
        }
        sessions[key] = {
            "memory": memory,
            "intention": IntentionAgent(),
            "orchestrator": OrchestrationAgent(agent_registry=registry, memory_manager=memory),
            "session_id": sid,
        }
    return sessions[key]


@app.get("/", response_class=HTMLResponse)
async def index():
    html_path = "web/index.html"
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())
    except FileNotFoundError:
        return HTMLResponse("<h1>Travel Agent AI</h1><p>Web UI coming soon.</p>")


@app.get("/api/health")
async def api_health():
    ok, msg = await health_check()
    return {"healthy": ok, "message": msg}


@app.post("/api/chat", response_model=ChatResponse)
async def api_chat(req: ChatRequest):
    sess = _get_or_create_session(req.user_id, req.session_id)
    memory: MemoryManager = sess["memory"]
    intention_agent: IntentionAgent = sess["intention"]
    orchestrator: OrchestrationAgent = sess["orchestrator"]

    lt_summary = await memory.get_long_term_summary()
    recent = memory.short_term.get_context_string(5)
    ctx = ""
    if lt_summary:
        ctx += f"[长期记忆]\n{lt_summary}\n"
    if recent and recent != "无历史对话":
        ctx += recent

    rc = RESILIENCE_CONFIG
    intention = await retry_with_backoff(
        lambda: intention_agent.run({"query": req.message, "context": ctx or "无历史对话"}),
        max_retries=rc["max_retries"],
    )

    memory.add_message("user", req.message)

    result = await retry_with_backoff(
        lambda: orchestrator.run(intention),
        max_retries=rc["max_retries"],
    )

    memory.add_message("assistant", json.dumps(result, ensure_ascii=False))

    return ChatResponse(
        session_id=sess["session_id"],
        intention=result.get("intention", {}),
        results=result.get("results", []),
        status=result.get("status", "unknown"),
    )


@app.get("/api/history/{user_id}")
async def api_history(user_id: str):
    from context.long_term_memory import LongTermMemory
    ltm = LongTermMemory(user_id)
    return {
        "trips": ltm.get_trip_history(20),
        "preferences": ltm.get_preference(),
        "statistics": ltm.get_statistics(),
    }


def start():
    import uvicorn
    uvicorn.run("web.app:app", host=WEB_CONFIG["host"], port=WEB_CONFIG["port"], reload=True)


if __name__ == "__main__":
    start()
