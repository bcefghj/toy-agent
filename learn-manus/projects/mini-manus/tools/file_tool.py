import os
from .base import BaseTool

WORKSPACE = "./workspace"


class FileReadTool(BaseTool):
    name = "file_read"
    description = (
        "读取文件内容。只能读取 workspace 目录下的文件。"
        "适用场景：查看已生成的文件内容、读取数据文件。"
    )

    def get_parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "文件名（不含路径），如 result.txt",
                }
            },
            "required": ["filename"],
        }

    async def execute(self, filename: str) -> str:
        path = os.path.join(WORKSPACE, os.path.basename(filename))
        if not os.path.exists(path):
            return f"文件不存在：{filename}"
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            return content if content else "文件为空"
        except Exception as e:
            return f"读取失败：{str(e)}"


class FileWriteTool(BaseTool):
    name = "file_write"
    description = (
        "将内容写入文件。文件保存在 workspace 目录下。"
        "适用场景：保存分析结果、生成报告、存储数据。"
    )

    def get_parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "文件名（不含路径），如 report.md",
                },
                "content": {
                    "type": "string",
                    "description": "要写入的文件内容",
                },
            },
            "required": ["filename", "content"],
        }

    async def execute(self, filename: str, content: str) -> str:
        os.makedirs(WORKSPACE, exist_ok=True)
        path = os.path.join(WORKSPACE, os.path.basename(filename))
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"文件已保存：{path}（{len(content)} 字符）"
        except Exception as e:
            return f"写入失败：{str(e)}"
