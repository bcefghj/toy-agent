"""问答智能体 — 回答目的地相关问题、旅行常识等"""
from typing import Dict, Optional

from app.agents.base import BaseAgent
from app import llm


class QAAgent(BaseAgent):
    name = "travel_qa"
    description = "旅行问答助手"

    @property
    def system_prompt(self) -> str:
        return """你是一位博学的旅行顾问，熟悉国内外各大热门旅行目的地。
请用亲切、专业的语气回答用户关于旅行的问题。

回答要求：
1. 信息准确、实用、具体
2. 适当推荐具体的景点、餐厅、交通方式
3. 如涉及费用，给出参考价格范围
4. 提供一些当地人才知道的小贴士
5. 如果用户的问题与当前行程上下文相关，结合上下文回答
6. 回答控制在 300 字以内，简洁明了
7. 使用 Markdown 格式让回答更清晰"""

    async def answer(self, question: str, context: Optional[Dict] = None) -> str:
        """回答旅行相关问题（流式返回）"""
        return await self.run(question, context)

    async def answer_stream(self, question: str, context: Optional[Dict] = None):
        """流式回答"""
        messages = self._build_messages(question, context)
        async for chunk in llm.chat_stream(messages):
            yield chunk
