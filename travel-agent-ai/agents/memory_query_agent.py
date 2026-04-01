"""
MemoryQueryAgent — answers questions about the user's own history
(past trips, preferences, previous conversations).
"""
import json
import logging
from typing import Any, Dict, List

from agents.base import BaseAgent
from utils.llm_client import chat_completion

logger = logging.getLogger(__name__)


class MemoryQueryAgent(BaseAgent):
    def __init__(self, memory_manager=None, **kwargs):
        super().__init__(name="MemoryQueryAgent")
        self.memory = memory_manager

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        context = input_data.get("context", {})
        query = context.get("rewritten_query", "")

        trips, prefs, chat_summary = [], {}, ""
        if self.memory:
            trips = self.memory.long_term.get_trip_history(limit=50)
            prefs = self.memory.long_term.get_preference()
            try:
                chat_summary = await self.memory.get_long_term_summary(30)
            except Exception:
                pass

        trip_text = self._fmt_trips(trips)
        pref_text = json.dumps(prefs, ensure_ascii=False, indent=2) if prefs else "（无）"

        prompt = f"""你是个人记忆助手，基于用户历史回答问题。

【用户问题】{query}

【旅行历史】
{trip_text}

【用户偏好】
{pref_text}

【历史对话摘要】
{chat_summary or '（无）'}

如无相关记录请诚实说明。"""

        try:
            answer = await chat_completion([
                {"role": "system", "content": "你是个人记忆助手。"},
                {"role": "user", "content": prompt},
            ])
            return {"status": "success", "query": query, "answer": answer}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @staticmethod
    def _fmt_trips(trips: List[Dict]) -> str:
        if not trips:
            return "（无）"
        lines = []
        for i, t in enumerate(trips, 1):
            o, d = t.get("origin", "?"), t.get("destination", "?")
            sd = t.get("start_date", "")
            p = t.get("purpose", "")
            lines.append(f"{i}. {o} → {d} ({sd}) - {p}")
        return "\n".join(lines)
