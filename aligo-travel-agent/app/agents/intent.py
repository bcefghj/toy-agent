"""意图识别智能体 — 快慢车道混合设计（参考 AliGo 架构）

快车道：基于规则引擎的关键词匹配，零延迟直接路由
慢车道：调用 LLM 进行复杂意图分析和多意图融合
"""
import json
import logging
import re
from typing import Dict, List, Optional

from app.agents.base import BaseAgent

logger = logging.getLogger(__name__)

# ── 快车道规则 ────────────────────────────────────────────────

_FAST_RULES: dict[str, list[str]] = {
    "trip_plan": [
        r"(想|要|打算|准备).*(去|到).*(旅游|旅行|玩|出行|度假|游)",
        r"规划.*(行程|路线|旅行)",
        r"(出差|出行).*(去|到)",
        r"(帮我|请).*(规划|安排|推荐).*(行程|旅行|旅游)",
        r"(\d+)天.*游",
        r"(自驾|自由行|跟团)",
    ],
    "budget_query": [
        r"(多少|花|需要|大概|大约).*(钱|费用|预算|花费|开销)",
        r"预算.*(多少|够|分析|明细)",
        r"(省钱|便宜|划算|性价比)",
    ],
    "info_query": [
        r"(天气|气候|温度|穿什么)",
        r"(怎么去|怎么到|交通|航班|高铁|火车)",
        r"(攻略|推荐|有什么好玩|景点|美食|酒店)",
        r"(签证|证件|注意事项)",
    ],
    "modify_plan": [
        r"(修改|调整|换|改|更换|不要|删除|去掉)",
        r"(重新|再).*规划",
    ],
}


def fast_classify(text: str) -> Optional[str]:
    """快车道：规则匹配，命中返回意图，未命中返回 None"""
    for intent, patterns in _FAST_RULES.items():
        for p in patterns:
            if re.search(p, text):
                return intent
    return None


# ── 慢车道 LLM 智能体 ────────────────────────────────────────

class IntentAgent(BaseAgent):
    name = "intent_recognition"
    description = "意图识别与信息抽取"

    @property
    def system_prompt(self) -> str:
        return """你是一位专业的意图识别专家。请分析用户输入，完成以下任务：

1. **意图分类**（从以下类型中选择一个最匹配的）：
   - trip_plan：用户想规划一次旅行或出差
   - budget_query：用户想了解旅行费用
   - info_query：用户想查询目的地信息（天气/交通/攻略等）
   - modify_plan：用户想修改已有行程
   - general_chat：一般闲聊或其他

2. **信息抽取**（从用户输入中提取以下字段，没有提到的填空字符串）：
   - destination：目的地
   - start_date：出发日期
   - end_date：返回日期
   - days：天数
   - people_count：人数
   - budget：预算（数字，单位元）
   - preferences：偏好列表
   - purpose：目的（旅游/出差）

3. **缺失字段**：列出对于行程规划来说还缺失的关键字段名称

请严格以 JSON 格式输出，格式如下：
```json
{
  "intent": "trip_plan",
  "confidence": 0.95,
  "context_update": {
    "destination": "三亚",
    "start_date": "",
    "end_date": "",
    "days": 3,
    "people_count": 2,
    "budget": 5000,
    "preferences": ["海边", "美食"],
    "purpose": "旅游"
  },
  "missing_fields": ["start_date", "budget"]
}
```

注意：
- 如果用户说"3天2晚"，days=3
- 如果用户说"下周五"，请推算实际日期
- 预算如果有"k""千"等，转换为数字
- 只输出 JSON，不要其他内容"""

    @property
    def temperature(self) -> float:
        return 0.2

    async def recognize(self, user_input: str, context: Optional[Dict] = None) -> Dict:
        """综合快慢车道识别意图"""
        fast_result = fast_classify(user_input)

        if fast_result:
            try:
                detail = await self.run_json(user_input, context)
                detail["intent"] = fast_result
                return detail
            except Exception as e:
                logger.warning("Intent detail extraction failed: %s", e)
                return {
                    "intent": fast_result,
                    "confidence": 0.8,
                    "context_update": {},
                    "missing_fields": [],
                }

        try:
            return await self.run_json(user_input, context)
        except Exception as e:
            logger.warning("Intent recognition failed: %s", e)
            return {
                "intent": "general_chat",
                "confidence": 0.5,
                "context_update": {},
                "missing_fields": [],
            }
