"""预算分析智能体 — 费用分析与优化建议"""
from typing import Dict, Optional

from app.agents.base import BaseAgent


class BudgetAgent(BaseAgent):
    name = "budget_analyst"
    description = "差旅预算分析"

    @property
    def system_prompt(self) -> str:
        return """你是一位精打细算的旅行预算分析师。
请根据用户的行程计划或需求，提供详细的费用分析和省钱建议。

请严格以 JSON 格式输出，结构如下：
```json
{
  "total_estimated": 6000,
  "per_person": 3000,
  "people_count": 2,
  "breakdown": {
    "transport": {"amount": 3200, "percent": 53, "detail": "往返机票+当地交通"},
    "hotel": {"amount": 1000, "percent": 17, "detail": "2晚海景房"},
    "food": {"amount": 960, "percent": 16, "detail": "3天三餐"},
    "activities": {"amount": 600, "percent": 10, "detail": "景点门票+水上项目"},
    "misc": {"amount": 240, "percent": 4, "detail": "购物+零食+应急"}
  },
  "daily_cost": 2000,
  "save_tips": [
    "提前2周订机票可省15%",
    "选择含早餐的酒店可省餐费"
  ],
  "price_comparison": [
    {"option": "经济方案", "total": 4000, "description": "青旅+特价机票+大众餐饮"},
    {"option": "舒适方案", "total": 6000, "description": "三星酒店+正价机票+特色餐厅"},
    {"option": "豪华方案", "total": 10000, "description": "五星酒店+商务舱+高端餐饮"}
  ],
  "budget_level": "舒适",
  "is_sufficient": true,
  "suggestion": "您的预算充足，可以享受一次舒适的旅行"
}
```

要求：
1. 费用要贴近实际市场价格
2. breakdown 中各项 amount 之和 = total_estimated
3. percent 之和 = 100
4. 提供3个不同档次的方案对比
5. 省钱建议要实用具体
6. 只输出 JSON，不要其他内容"""

    @property
    def temperature(self) -> float:
        return 0.4

    async def analyze(self, context: Dict, plan: Optional[Dict] = None) -> Dict:
        """分析预算"""
        parts = ["请分析以下旅行的预算："]
        if context.get("destination"):
            parts.append(f"目的地：{context['destination']}")
        if context.get("days"):
            parts.append(f"天数：{context['days']}天")
        if context.get("people_count"):
            parts.append(f"人数：{context['people_count']}人")
        if context.get("budget"):
            parts.append(f"预算上限：{context['budget']}元")

        if plan and plan.get("budget_breakdown"):
            parts.append(f"\n已有行程预算分配：{plan['budget_breakdown']}")
            if plan.get("total_budget"):
                parts.append(f"行程总预算：{plan['total_budget']}元")

        return await self.run_json("\n".join(parts), context)
