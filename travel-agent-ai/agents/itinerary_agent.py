"""
ItineraryPlanningAgent — generates a detailed travel itinerary by
combining collected events, preferences, and previous agent outputs.
"""
import json
import logging
from datetime import datetime
from typing import Any, Dict

from agents.base import BaseAgent
from utils.llm_client import chat_completion
from utils.json_parser import robust_json_parse

logger = logging.getLogger(__name__)


class ItineraryPlanningAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(name="ItineraryPlanningAgent")

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        context = input_data.get("context", {})
        query = context.get("rewritten_query", "")
        previous = input_data.get("previous_results", [])
        prefs = context.get("user_preferences", {})

        now = datetime.now()
        month = now.month
        season = "冬季" if month in (12, 1, 2) else "春季" if month in (3, 4, 5) else "夏季" if month in (6, 7, 8) else "秋季"

        pref_text = ""
        if prefs:
            parts = ["【用户偏好】"]
            for k, v in prefs.items():
                if v:
                    parts.append(f"• {k}: {v}")
            if len(parts) > 1:
                pref_text = "\n".join(parts)

        # Extract sub-agent data from previous results
        sub_data = {}
        for p in previous:
            if isinstance(p, dict) and p.get("status") == "success":
                sub_data[p["agent_name"]] = p["data"]

        prompt = f"""你是高级行程规划专家。

【当前时间】{now.strftime("%Y年%m月%d日")} {season}
【用户需求】{query}
{pref_text}

【已收集信息】
{json.dumps(sub_data, ensure_ascii=False, indent=2)}

请输出完整行程JSON：
{{
  "itinerary": {{
    "title": "行程标题",
    "duration": "X天Y夜",
    "daily_plans": [
      {{
        "day": 1,
        "activities": [
          {{"time": "09:00", "activity": "活动名", "description": "描述", "transport": "交通"}}
        ],
        "meals": {{"lunch": "推荐", "dinner": "推荐"}}
      }}
    ],
    "notes": ["注意事项"]
  }},
  "planning_complete": true
}}"""

        try:
            text = await chat_completion([{"role": "user", "content": prompt}])
            return robust_json_parse(text)
        except Exception as e:
            logger.error("Itinerary planning failed: %s", e)
            return {
                "itinerary": {"title": "行程规划", "duration": "待定", "daily_plans": [], "notes": []},
                "planning_complete": False,
                "error": str(e),
            }
