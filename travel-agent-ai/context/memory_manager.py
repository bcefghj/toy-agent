"""
Unified memory manager — bridges short-term and long-term memory.
"""
import logging
from typing import Dict, Any

from utils.llm_client import chat_completion
from context.short_term_memory import ShortTermMemory
from context.long_term_memory import LongTermMemory

logger = logging.getLogger(__name__)


class MemoryManager:
    def __init__(self, user_id: str, session_id: str, storage_path: str = "data/memory"):
        self.user_id = user_id
        self.session_id = session_id
        self.short_term = ShortTermMemory(max_turns=10)
        self.long_term = LongTermMemory(user_id, storage_path)

    def add_message(self, role: str, content: str):
        self.short_term.add_message(role, content)
        self.long_term.add_chat_message(role, content, self.session_id)

    def get_full_context(self) -> Dict[str, Any]:
        return {
            "short_term": {
                "recent_dialogue": self.short_term.get_recent(5),
                "statistics": self.short_term.get_statistics(),
            },
            "long_term": {
                "preferences": self.long_term.get_preference(),
                "trip_history": self.long_term.get_trip_history(5),
                "statistics": self.long_term.get_statistics(),
            },
        }

    async def get_long_term_summary(self, max_messages: int = 50) -> str:
        """Use LLM to summarize cross-session history."""
        history = self.long_term.get_chat_history(limit=max_messages)
        other_sessions = [m for m in history if m.get("session_id") != self.session_id]
        trips = self.long_term.get_trip_history(limit=20)

        if not other_sessions and not trips:
            return ""

        history_text = "\n".join(
            f"[{m.get('timestamp','')}] {m['role']}: {m['content']}"
            for m in other_sessions[-max_messages:]
        ) or "（无）"

        trip_text = "\n".join(
            f"{t.get('origin','?')} → {t.get('destination','?')} ({t.get('start_date','')}) - {t.get('purpose','')}"
            for t in trips
        ) or "（无）"

        prompt = (
            "请总结以下用户历史信息（不超过200字）：\n"
            f"【聊天记录】\n{history_text}\n\n"
            f"【行程记录】\n{trip_text}"
        )
        try:
            return await chat_completion(
                [{"role": "user", "content": prompt}],
                max_tokens=300,
            )
        except Exception as e:
            logger.error("Failed to summarize history: %s", e)
            return ""

    def end_session(self):
        self.short_term.clear()
