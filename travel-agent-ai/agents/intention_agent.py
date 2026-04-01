"""
IntentionAgent — analyses user query, recognises intents, and produces
a structured agent_schedule for the OrchestrationAgent.
"""
import json
import logging
from datetime import datetime
from typing import Any, Dict, List

from agents.base import BaseAgent
from utils.llm_client import chat_completion
from utils.json_parser import robust_json_parse

logger = logging.getLogger(__name__)

AGENT_DESCRIPTIONS = """
1. event_collection — 提取出发地、目的地、日期等行程基础信息
2. preference — 识别并记录用户的长期偏好（酒店、航空公司、座位等）
3. itinerary_planning — 综合所有信息生成详细行程规划
4. information_query — 天气查询、联网搜索实时信息
5. rag_knowledge — 检索企业差旅知识库（报销标准、预订指南等）
6. memory_query — 查询用户的历史行程和偏好记录
"""


class IntentionAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(name="IntentionAgent")

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        user_query: str = input_data.get("query", "")
        context_str: str = input_data.get("context", "无历史对话")

        now = datetime.now()
        current_time = now.strftime("%Y年%m月%d日 %H:%M")
        weekday = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"][now.weekday()]

        prompt = f"""你是一个高级意图识别专家。分析用户查询，识别意图并输出结构化决策。

【当前时间】{current_time} {weekday}

【用户Query】{user_query}

【对话历史上下文】
{context_str}

【可调度的子智能体】
{AGENT_DESCRIPTIONS}

【意图区分原则】
- "我去过北京吗？" → memory_query（用户历史）
- "北京有什么好玩的？" → information_query（客观信息）
- "我想去北京" → itinerary_planning（规划行程）
- 涉及"我的/我过去的" → 优先 memory_query

【优先级规则】
- Priority 1（并行）: memory_query, event_collection, preference, information_query, rag_knowledge
- Priority 2（依赖P1结果）: itinerary_planning

请严格输出以下JSON，不要有其他文本：
{{
    "reasoning": "推理过程",
    "intents": [
        {{"type": "意图类型", "confidence": 0.95, "description": "说明", "reason": "原因"}}
    ],
    "key_entities": {{
        "origin": "出发地", "destination": "目的地",
        "date": "日期", "duration": "时长", "other": "其他"
    }},
    "rewritten_query": "标准化后的查询",
    "agent_schedule": [
        {{"agent_name": "子智能体名称", "priority": 1, "reason": "原因", "expected_output": "期望输出"}}
    ]
}}"""

        messages = [
            {"role": "system", "content": "你是意图识别专家，只输出JSON。"},
            {"role": "user", "content": prompt},
        ]
        try:
            text = await chat_completion(messages)
            result = robust_json_parse(text)
        except Exception as e:
            logger.error("Intent recognition failed: %s", e)
            result = {
                "reasoning": f"意图识别出错: {e}",
                "intents": [{"type": "information_query", "confidence": 0.5,
                             "description": "默认查询", "reason": "解析失败"}],
                "key_entities": {},
                "rewritten_query": user_query,
                "agent_schedule": [
                    {"agent_name": "information_query", "priority": 1,
                     "reason": "默认", "expected_output": "查询结果"}
                ],
            }
        return result
