import json
from datetime import datetime

from llm import LLM
from tools.file_tool import FileReadTool, FileWriteTool
from tools.python_exec import PythonExecuteTool
from tools.search import WebSearchTool

SYSTEM_PROMPT = """你是 Mini-Manus，一个自主完成任务的 AI 助手。

可用工具：
- web_search: 搜索互联网获取实时信息
- python_execute: 执行Python代码（计算、分析、文件处理）
- file_read: 读取 workspace 目录下的文件
- file_write: 将内容写入 workspace 目录下的文件

工作原则：
1. 仔细理解用户需求，必要时将任务分解为步骤
2. 选择最合适的工具完成每个步骤
3. 如果工具调用失败，分析错误原因并调整策略
4. 确保最终输出完整、准确
5. 完成任务后给出清晰的最终总结，不再调用工具"""

COLORS = {
    "THOUGHT": "\033[94m",
    "ACTION": "\033[92m",
    "OBSERVATION": "\033[93m",
    "FINAL": "\033[95m",
    "ERROR": "\033[91m",
}
RESET = "\033[0m"


def log(level: str, content: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    color = COLORS.get(level, "")
    print(f"[{ts}] {color}[{level}]{RESET} {content}")


class MiniManus:
    def __init__(self, llm: LLM, max_steps: int = 20):
        self.llm = llm
        self.max_steps = max_steps
        self.tools = [
            WebSearchTool(),
            PythonExecuteTool(),
            FileReadTool(),
            FileWriteTool(),
        ]
        self.tool_map = {t.name: t for t in self.tools}

    def _tools_schema(self) -> list:
        return [t.get_schema() for t in self.tools]

    async def run(self, task: str) -> str:
        print(f"\n{'=' * 60}")
        print(f"任务：{task}")
        print(f"{'=' * 60}\n")

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": task},
        ]

        for step in range(1, self.max_steps + 1):
            log("THOUGHT", f"第 {step}/{self.max_steps} 步，思考中…")

            response = await self.llm.chat(messages=messages, tools=self._tools_schema())

            if not response.has_tool_calls:
                log("FINAL", "任务完成！")
                final = response.content or ""
                print(f"\n{'=' * 60}\n{final}\n{'=' * 60}\n")
                return final

            # 将 assistant 消息（含工具调用）加入历史
            messages.append(
                {
                    "role": "assistant",
                    "content": response.content or "",
                    "tool_calls": [
                        {
                            "id": tc["id"],
                            "type": "function",
                            "function": {
                                "name": tc["name"],
                                "arguments": json.dumps(tc["parameters"], ensure_ascii=False),
                            },
                        }
                        for tc in response.tool_calls
                    ],
                }
            )

            for tc in response.tool_calls:
                params_str = json.dumps(tc["parameters"], ensure_ascii=False)
                log("ACTION", f"{tc['name']}({params_str})")

                tool = self.tool_map.get(tc["name"])
                if not tool:
                    result = f"错误：工具 '{tc['name']}' 不存在"
                    log("ERROR", result)
                else:
                    try:
                        result = await tool.execute(**tc["parameters"])
                    except Exception as e:
                        result = f"工具执行异常：{str(e)}"
                        log("ERROR", result)

                preview = result[:300] + ("…" if len(result) > 300 else "")
                log("OBSERVATION", preview)

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result,
                    }
                )

        return "达到最大步数限制，任务可能未完全完成，请尝试更具体的描述"
