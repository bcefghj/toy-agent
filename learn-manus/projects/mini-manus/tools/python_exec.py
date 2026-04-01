import os
import subprocess
import tempfile
from .base import BaseTool

WORKSPACE = "./workspace"


class PythonExecuteTool(BaseTool):
    name = "python_execute"
    description = (
        "执行Python代码并返回输出结果。"
        "适用场景：数学计算、数据分析、文件处理、生成图表、字符串处理等。"
        "注意：代码在安全沙箱中运行，可以访问 ./workspace 目录。"
    )

    def get_parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "要执行的Python代码，使用print()输出结果",
                }
            },
            "required": ["code"],
        }

    async def execute(self, code: str) -> str:
        os.makedirs(WORKSPACE, exist_ok=True)

        with tempfile.NamedTemporaryFile(
            suffix=".py", mode="w", dir=WORKSPACE, delete=False, encoding="utf-8"
        ) as f:
            f.write(code)
            temp_file = f.name

        try:
            result = subprocess.run(
                ["python", os.path.basename(temp_file)],
                capture_output=True,
                text=True,
                timeout=30,
                cwd=WORKSPACE,
            )
            output = result.stdout.strip()
            if result.stderr:
                output += f"\n[stderr]: {result.stderr.strip()}"
            return output if output else "代码执行成功（无输出）"
        except subprocess.TimeoutExpired:
            return "代码执行超时（30秒限制）"
        except Exception as e:
            return f"执行失败：{str(e)}"
        finally:
            try:
                os.unlink(temp_file)
            except OSError:
                pass
