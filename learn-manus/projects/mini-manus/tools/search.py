import aiohttp
from .base import BaseTool


class WebSearchTool(BaseTool):
    name = "web_search"
    description = (
        "搜索互联网获取实时信息。"
        "适用场景：需要最新新闻、实时数据、不确定事实时。"
        "不适用：需要执行代码、操作文件的场景。"
    )

    def get_parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "搜索关键词，建议使用简洁的关键词",
                }
            },
            "required": ["query"],
        }

    async def execute(self, query: str) -> str:
        try:
            url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1&skip_disambig=1"
            headers = {"User-Agent": "Mozilla/5.0 Mini-Manus/1.0"}

            async with aiohttp.ClientSession() as session:
                async with session.get(
                    url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)
                ) as resp:
                    data = await resp.json(content_type=None)

            results = []
            if data.get("AbstractText"):
                results.append(f"摘要：{data['AbstractText']}")
            for item in data.get("RelatedTopics", [])[:5]:
                if isinstance(item, dict) and item.get("Text"):
                    results.append(f"• {item['Text']}")

            return "\n".join(results) if results else f"未找到 '{query}' 的直接结果，建议换个关键词"

        except Exception as e:
            return f"搜索失败：{str(e)}"
