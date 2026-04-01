"""
Short-term (session-scoped) sliding-window conversation memory.
"""
from typing import List, Dict, Any
from datetime import datetime


class ShortTermMemory:
    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns
        self.messages: List[Dict[str, Any]] = []

    def add_message(self, role: str, content: str, metadata: Dict = None):
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {},
        })
        max_msgs = self.max_turns * 2
        if len(self.messages) > max_msgs:
            self.messages = self.messages[-max_msgs:]

    def get_recent(self, n_turns: int = None) -> List[Dict[str, Any]]:
        if n_turns is None:
            return list(self.messages)
        n = n_turns * 2
        return self.messages[-n:] if len(self.messages) > n else list(self.messages)

    def get_context_string(self, n_turns: int = 5) -> str:
        msgs = self.get_recent(n_turns)
        if not msgs:
            return "无历史对话"
        lines = []
        for m in msgs:
            role = "用户" if m["role"] == "user" else "助手"
            lines.append(f"{role}: {m['content']}")
        return "\n".join(lines)

    def clear(self):
        self.messages.clear()

    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_messages": len(self.messages),
            "max_turns": self.max_turns,
        }
