"""
EventCollectionAgent — extracts travel essentials: origin, destination,
dates, duration, purpose from the user query.
"""
import json
import logging
from datetime import datetime
from typing import Any, Dict

from agents.base import BaseAgent
from utils.llm_client import chat_completion
from utils.json_parser import robust_json_parse

logger = logging.getLogger(__name__)


class EventCollectionAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(name="EventCollectionAgent")

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        context = input_data.get("context", {})
        query = context.get("rewritten_query", "")
        prefs = context.get("user_preferences", {})

        now = datetime.now()
        date_str = now.strftime("%Y年%m月%d日")
        weekday = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"][now.weekday()]

        bg = ""
        if prefs.get("home_location"):
            bg = f"\n用户家庭住址: {prefs['home_location']}（可推断出发地）"

        prompt = f"""你是事项收集专家，提取旅行基础信息。

【当前时间】{date_str} {weekday}
{bg}
【用户输入】{query}

提取以下信息，缺失的设为null，日期用YYYY-MM-DD格式：
输出严格JSON：
{{
  "origin": "出发地",
  "destination": "目的地",
  "start_date": "YYYY-MM-DD",
  "end_date": "YYYY-MM-DD",
  "duration_days": 数字,
  "trip_purpose": "目的",
  "missing_info": ["缺失项"],
  "summary": "一句话总结"
}}"""

        try:
            text = await chat_completion(
                [{"role": "user", "content": prompt}],
            )
            return robust_json_parse(text)
        except Exception as e:
            logger.error("Event collection failed: %s", e)
            return {"missing_info": ["所有信息"], "error": str(e)}
