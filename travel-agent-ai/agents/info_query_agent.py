"""
InformationQueryAgent — weather (wttr.in) and web search (DuckDuckGo).
"""
import json
import logging
import re
from datetime import datetime
from typing import Any, Dict, List

import httpx

from agents.base import BaseAgent
from utils.llm_client import chat_completion

logger = logging.getLogger(__name__)

try:
    from duckduckgo_search import DDGS
    DDGS_AVAILABLE = True
except ImportError:
    DDGS_AVAILABLE = False

COMMON_CITIES = [
    "北京", "上海", "广州", "深圳", "杭州", "南京", "成都", "武汉", "西安", "苏州",
    "天津", "重庆", "厦门", "青岛", "大连", "宁波", "无锡", "长沙", "郑州", "济南",
    "哈尔滨", "沈阳", "昆明", "合肥", "福州", "石家庄", "南昌", "贵阳", "太原", "南宁",
    "拉萨", "三亚", "丽江", "桂林",
]


class InformationQueryAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(name="InformationQueryAgent")

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        context = input_data.get("context", {})
        query = context.get("rewritten_query", "")

        if self._is_weather(query):
            result = await self._weather(query)
            if result.get("query_success"):
                return result

        return await self._web_search(query)

    @staticmethod
    def _is_weather(q: str) -> bool:
        return any(k in q for k in ("天气", "气温", "下雨", "预报"))

    @staticmethod
    def _extract_city(query: str) -> str:
        for c in COMMON_CITIES:
            if c in query:
                return c
        m = re.search(r"[\u4e00-\u9fa5]{2,6}", query)
        return m.group(0) if m else ""

    async def _weather(self, query: str) -> Dict[str, Any]:
        city = self._extract_city(query)
        if not city:
            return {"query_success": False, "results": {"message": "未识别到城市"}}

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"https://wttr.in/{city}?format=j1",
                    headers={"User-Agent": "curl/7.64.1"},
                )
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            return {"query_success": False, "results": {"message": f"天气接口不可用: {e}"}}

        cur = data.get("current_condition", [{}])[0]
        desc = (cur.get("weatherDesc", [{}])[0].get("value") or "—")
        summary = f"{city}当前天气：{desc}，气温 {cur.get('temp_C', '?')}°C，湿度 {cur.get('humidity', '?')}%。"

        forecasts = []
        for day in data.get("weather", [])[:3]:
            d = day.get("date", "")
            lo, hi = day.get("mintempC", "?"), day.get("maxtempC", "?")
            forecasts.append(f"{d}: {lo}~{hi}°C")
        if forecasts:
            summary += " 未来几日：" + "；".join(forecasts)

        return {
            "query_type": "天气查询",
            "query_success": True,
            "results": {"summary": summary, "sources": [{"url": "https://wttr.in", "title": "wttr.in"}]},
        }

    async def _web_search(self, query: str) -> Dict[str, Any]:
        if not DDGS_AVAILABLE:
            return {"query_success": False, "results": {"message": "搜索库未安装，请运行 pip install duckduckgo-search"}}

        try:
            ddgs = DDGS()
            raw = list(ddgs.text(query, max_results=8, safesearch="on", region="cn-zh"))
            results = [
                {"title": r.get("title", ""), "snippet": r.get("body", ""), "url": r.get("href", "")}
                for r in raw if r.get("href", "").startswith("http")
            ][:5]
        except Exception as e:
            return {"query_success": False, "results": {"error": f"搜索失败: {e}"}}

        if not results:
            return {"query_success": False, "results": {"message": "未找到结果"}}

        summary = await self._summarize(query, results)
        return {
            "query_type": "网络搜索",
            "query_success": True,
            "results": {"summary": summary, "sources": results},
        }

    @staticmethod
    async def _summarize(query: str, results: List[Dict]) -> str:
        text = "\n".join(f"{i}. {r['title']}\n{r['snippet']}" for i, r in enumerate(results, 1))
        prompt = f"根据搜索结果简洁回答问题。\n问题: {query}\n搜索结果:\n{text}"
        try:
            return await chat_completion([{"role": "user", "content": prompt}], max_tokens=500)
        except Exception:
            return "搜索成功，但摘要生成失败"
