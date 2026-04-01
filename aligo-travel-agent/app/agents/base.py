"""智能体基类 — 所有子智能体继承此类"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional

from app import llm


class BaseAgent(ABC):
    """所有智能体的抽象基类"""

    name: str = "base"
    description: str = ""

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        ...

    async def run(self, user_input: str, context: Optional[Dict] = None) -> str:
        """非流式调用"""
        messages = self._build_messages(user_input, context)
        return await llm.chat(messages, temperature=self.temperature)

    async def run_json(self, user_input: str, context: Optional[Dict] = None) -> Dict:
        """调用并返回 JSON"""
        messages = self._build_messages(user_input, context)
        return await llm.chat_json(messages, temperature=0.3)

    @property
    def temperature(self) -> float:
        return 0.7

    def _build_messages(self, user_input: str, context: Optional[Dict] = None) -> List[Dict]:
        sys_content = self.system_prompt
        if context:
            ctx_str = self._format_ctx(context)
            if ctx_str:
                sys_content += f"\n\n当前上下文信息:\n{ctx_str}"
        messages: List[Dict] = [
            {"role": "system", "content": sys_content},
            {"role": "user", "content": user_input},
        ]
        return messages

    @staticmethod
    def _format_ctx(ctx: Dict) -> str:
        lines: List[str] = []
        for k, v in ctx.items():
            if v and v != 0 and v != 0.0 and v != []:
                lines.append(f"- {k}: {v}")
        return "\n".join(lines)
