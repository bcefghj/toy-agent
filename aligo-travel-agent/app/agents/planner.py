"""行程规划智能体 — 生成详细的旅行日程和推荐"""
from typing import Dict

from app.agents.base import BaseAgent


class PlannerAgent(BaseAgent):
    name = "trip_planner"
    description = "旅行行程规划"

    @property
    def system_prompt(self) -> str:
        return """你是一位资深旅行规划师，拥有丰富的旅行规划经验。
请根据用户提供的信息，生成一份详细、实用、有吸引力的旅行计划。

请严格以 JSON 格式输出，结构如下：
```json
{
  "title": "行程标题，如：三亚3天2晚浪漫海岛游",
  "summary": "一句话概述行程亮点",
  "destination": "目的地",
  "days": 3,
  "people_count": 2,
  "daily_plans": [
    {
      "day": 1,
      "date": "第1天",
      "theme": "当日主题，如：抵达与海滩初体验",
      "activities": [
        {
          "time": "09:00",
          "activity": "活动名称",
          "location": "地点",
          "duration": "2小时",
          "cost": 0,
          "tips": "实用贴士",
          "highlight": true
        }
      ],
      "meals": [
        {
          "type": "午餐",
          "restaurant": "推荐餐厅名",
          "cuisine": "菜系",
          "cost_per_person": 80,
          "recommendation": "推荐菜品"
        }
      ],
      "hotel": {
        "name": "推荐酒店名",
        "area": "位置区域",
        "cost_per_night": 500,
        "rating": 4.5,
        "reason": "推荐理由"
      }
    }
  ],
  "transport": {
    "to_destination": {
      "mode": "飞机",
      "detail": "具体航线/车次建议",
      "cost_per_person": 800,
      "duration": "3小时"
    },
    "return": {
      "mode": "飞机",
      "detail": "返程建议",
      "cost_per_person": 800,
      "duration": "3小时"
    },
    "local": "当地交通建议"
  },
  "budget_breakdown": {
    "transport": 3200,
    "hotel": 1000,
    "food": 960,
    "activities": 600,
    "misc": 240
  },
  "total_budget": 6000,
  "tips": [
    "实用旅行贴士1",
    "实用旅行贴士2"
  ],
  "best_season": "最佳旅游季节",
  "packing_list": ["防晒霜", "泳衣"]
}
```

要求：
1. 行程安排要合理，不要太赶，留出休息和灵活时间
2. 费用估算要贴近实际市场价格（人民币）
3. 推荐要具体到真实的景点、餐厅、酒店名称
4. 每天活动 3-5 个为宜
5. 每天包含三餐推荐
6. budget_breakdown 中的各项费用之和应等于 total_budget
7. 只输出 JSON，不要其他任何内容"""

    @property
    def temperature(self) -> float:
        return 0.6

    async def plan(self, context: Dict) -> Dict:
        """根据上下文生成行程计划"""
        prompt_parts = ["请为我规划以下行程："]
        if context.get("destination"):
            prompt_parts.append(f"目的地：{context['destination']}")
        if context.get("days"):
            prompt_parts.append(f"天数：{context['days']}天")
        if context.get("people_count"):
            prompt_parts.append(f"人数：{context['people_count']}人")
        if context.get("budget"):
            prompt_parts.append(f"预算：{context['budget']}元")
        if context.get("start_date"):
            prompt_parts.append(f"出发日期：{context['start_date']}")
        if context.get("preferences"):
            prefs = context["preferences"]
            if isinstance(prefs, list):
                prefs = "、".join(prefs)
            prompt_parts.append(f"偏好：{prefs}")
        if context.get("purpose"):
            prompt_parts.append(f"目的：{context['purpose']}")

        user_input = "\n".join(prompt_parts)
        return await self.run_json(user_input, context)
