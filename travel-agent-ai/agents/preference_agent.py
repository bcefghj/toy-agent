"""
PreferenceAgent — extracts and records user long-term preferences
such as hotel brands, airlines, seat choices, home location, etc.
"""
import json
import logging
from typing import Any, Dict

from agents.base import BaseAgent
from utils.llm_client import chat_completion
from utils.json_parser import robust_json_parse

logger = logging.getLogger(__name__)


class PreferenceAgent(BaseAgent):
    def __init__(self, memory_manager=None, **kwargs):
        super().__init__(name="PreferenceAgent")
        self.memory = memory_manager

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        context = input_data.get("context", {})
        query = context.get("rewritten_query", "")
        current_prefs = {}
        if self.memory:
            current_prefs = self.memory.long_term.get_preference()

        prompt = f"""你是用户偏好分析专家。

【已有偏好】
{json.dumps(current_prefs, ensure_ascii=False, indent=2)}

【用户输入】
{query}

请提取用户偏好，输出JSON：
{{
  "has_preferences": true,
  "preferences": [
    {{"type": "偏好类型(如home_location/hotel_brands/airlines/seat_preference等)", "value": "值", "action": "replace或append"}}
  ]
}}
如无偏好则 has_preferences 为 false, preferences 为空列表。"""

        try:
            text = await chat_completion([{"role": "user", "content": prompt}])
            return robust_json_parse(text)
        except Exception as e:
            logger.error("Preference extraction failed: %s", e)
            return {"has_preferences": False, "error": str(e)}
