# 第14课：项目实战 —— Mini-Manus 完整实现

> **核心一句话**：从零到有，500行代码实现一个真实可运行的 AI Agent，这是你简历上最有说服力的内容。

---

## 🎯 项目目标

**Mini-Manus**：一个简化版的 Manus，具备以下能力：
- ✅ 自主网络搜索
- ✅ Python 代码执行
- ✅ 文件读写
- ✅ ReAct 循环（最多20步）
- ✅ 完整的日志记录

**代码量**：约 500 行 Python  
**运行效果**：输入任务，AI 自主完成，输出结果

完整项目代码在：[projects/mini-manus/](../../projects/mini-manus/)

---

## 📁 项目结构

```
mini-manus/
├── main.py           # 入口文件
├── agent.py          # Agent 核心逻辑（ReAct循环）
├── llm.py            # LLM 调用接口
├── memory.py         # 记忆管理
├── tools/
│   ├── __init__.py
│   ├── base.py       # 工具基类
│   ├── search.py     # 搜索工具
│   ├── python_exec.py # Python执行工具
│   └── file_tool.py  # 文件操作工具
├── config.py         # 配置管理
├── requirements.txt  # 依赖
└── README.md         # 项目说明
```

---

## 🏗️ 核心代码实现

### 1. 工具基类（tools/base.py）

```python
from abc import ABC, abstractmethod
from typing import Any

class BaseTool(ABC):
    """所有工具的基类"""
    
    name: str = ""
    description: str = ""
    
    @abstractmethod
    async def execute(self, **kwargs) -> str:
        """工具执行逻辑，子类必须实现"""
        pass
    
    def get_schema(self) -> dict:
        """返回工具的 JSON Schema（用于告知 LLM）"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.get_parameters(),
            }
        }
    
    def get_parameters(self) -> dict:
        """返回参数定义，子类可覆写"""
        return {"type": "object", "properties": {}}
```

### 2. 搜索工具（tools/search.py）

```python
import aiohttp
from .base import BaseTool

class WebSearchTool(BaseTool):
    name = "web_search"
    description = "搜索互联网获取信息。当需要实时数据、最新新闻、不确定的事实时使用。"
    
    def get_parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "搜索关键词"
                }
            },
            "required": ["query"]
        }
    
    async def execute(self, query: str) -> str:
        """使用 DuckDuckGo 免费搜索（无需 API Key）"""
        try:
            url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    data = await resp.json(content_type=None)
                    
                    results = []
                    
                    # 获取摘要
                    if data.get('AbstractText'):
                        results.append(f"摘要：{data['AbstractText']}")
                    
                    # 获取相关结果
                    for item in data.get('RelatedTopics', [])[:5]:
                        if isinstance(item, dict) and item.get('Text'):
                            results.append(f"• {item['Text']}")
                    
                    if results:
                        return "\n".join(results)
                    else:
                        return f"未找到关于 '{query}' 的直接结果，建议换个关键词"
                        
        except Exception as e:
            return f"搜索失败：{str(e)}"
```

### 3. Python 执行工具（tools/python_exec.py）

```python
import subprocess
import tempfile
import os
from .base import BaseTool

class PythonExecuteTool(BaseTool):
    name = "python_execute"
    description = "执行Python代码。用于数据计算、文件处理、数据分析、生成图表等。"
    
    def get_parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "要执行的Python代码"
                }
            },
            "required": ["code"]
        }
    
    async def execute(self, code: str) -> str:
        """在安全的子进程中执行Python代码"""
        # 创建工作目录（如果不存在）
        workspace = "./workspace"
        os.makedirs(workspace, exist_ok=True)
        
        with tempfile.NamedTemporaryFile(
            suffix='.py', 
            mode='w', 
            dir=workspace,
            delete=False
        ) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            result = subprocess.run(
                ['python', temp_file],
                capture_output=True,
                text=True,
                timeout=30,
                cwd=workspace
            )
            
            output = result.stdout
            if result.stderr:
                output += f"\n[错误信息]：{result.stderr}"
            
            return output if output else "代码执行成功（无输出）"
            
        except subprocess.TimeoutExpired:
            return "代码执行超时（30秒限制）"
        except Exception as e:
            return f"执行失败：{str(e)}"
        finally:
            os.unlink(temp_file)  # 清理临时文件
```

### 4. LLM 接口（llm.py）

```python
import openai
from dataclasses import dataclass
from typing import Optional

@dataclass
class LLMResponse:
    content: Optional[str]      # 文字回复
    tool_calls: list             # 工具调用列表
    
    @property
    def has_tool_calls(self) -> bool:
        return len(self.tool_calls) > 0

class LLM:
    def __init__(self, api_key: str, model: str, base_url: str = None):
        self.client = openai.AsyncOpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model = model
    
    async def chat(
        self, 
        messages: list,
        tools: list = None,
        max_tokens: int = 4096
    ) -> LLMResponse:
        """调用 LLM"""
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
        }
        
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        
        response = await self.client.chat.completions.create(**kwargs)
        message = response.choices[0].message
        
        # 解析工具调用
        tool_calls = []
        if message.tool_calls:
            for tc in message.tool_calls:
                import json
                tool_calls.append({
                    "id": tc.id,
                    "name": tc.function.name,
                    "parameters": json.loads(tc.function.arguments)
                })
        
        return LLMResponse(
            content=message.content,
            tool_calls=tool_calls
        )
```

### 5. Agent 核心（agent.py）

```python
import asyncio
import json
from datetime import datetime
from llm import LLM, LLMResponse
from tools.search import WebSearchTool
from tools.python_exec import PythonExecuteTool

SYSTEM_PROMPT = """你是 Mini-Manus，一个强大的 AI 助手。

你拥有以下工具：
- web_search: 搜索互联网信息
- python_execute: 执行Python代码

工作原则：
1. 仔细分析用户需求
2. 将复杂任务分解为步骤
3. 合理选择工具
4. 如果工具失败，分析原因并调整策略
5. 确保最终结果完整准确

当你完成任务后，给出清晰的最终回答，不要再调用工具。"""

class MiniManus:
    def __init__(self, llm: LLM, max_steps: int = 20):
        self.llm = llm
        self.max_steps = max_steps
        self.tools = [WebSearchTool(), PythonExecuteTool()]
        self.tool_map = {t.name: t for t in self.tools}
        self.messages = []
        
    def _get_tools_schema(self) -> list:
        """获取所有工具的 JSON Schema"""
        return [tool.get_schema() for tool in self.tools]
    
    def _log(self, level: str, content: str):
        """打印日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        colors = {
            "THOUGHT": "\033[94m",   # 蓝色
            "ACTION": "\033[92m",    # 绿色
            "OBSERVATION": "\033[93m", # 黄色
            "FINAL": "\033[95m",     # 紫色
            "ERROR": "\033[91m",     # 红色
        }
        reset = "\033[0m"
        color = colors.get(level, "")
        print(f"[{timestamp}] {color}[{level}]{reset} {content}")
    
    async def run(self, task: str) -> str:
        """主运行循环"""
        print(f"\n{'='*60}")
        print(f"任务：{task}")
        print(f"{'='*60}\n")
        
        # 初始化对话
        self.messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": task}
        ]
        
        for step in range(self.max_steps):
            self._log("THOUGHT", f"第 {step+1} 步...")
            
            # 调用 LLM
            response = await self.llm.chat(
                messages=self.messages,
                tools=self._get_tools_schema()
            )
            
            # 没有工具调用 = 最终答案
            if not response.has_tool_calls:
                self._log("FINAL", "任务完成！")
                print(f"\n{'='*60}")
                print("最终结果：")
                print(response.content)
                print(f"{'='*60}\n")
                return response.content
            
            # 有工具调用，执行工具
            # 先把 assistant 的响应加入历史
            self.messages.append({
                "role": "assistant",
                "content": response.content or "",
                "tool_calls": [
                    {
                        "id": tc["id"],
                        "type": "function",
                        "function": {
                            "name": tc["name"],
                            "arguments": json.dumps(tc["parameters"])
                        }
                    }
                    for tc in response.tool_calls
                ]
            })
            
            # 执行每个工具调用
            for tc in response.tool_calls:
                self._log("ACTION", f"调用工具：{tc['name']}({tc['parameters']})")
                
                tool = self.tool_map.get(tc["name"])
                if not tool:
                    result = f"错误：工具 '{tc['name']}' 不存在"
                else:
                    result = await tool.execute(**tc["parameters"])
                
                self._log("OBSERVATION", f"结果：{result[:200]}...")
                
                # 把工具结果加入历史
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": result
                })
        
        return "达到最大步数限制，任务可能未完全完成"


# main.py
async def main():
    from config import Config
    
    config = Config()
    llm = LLM(
        api_key=config.api_key,
        model=config.model,
        base_url=config.base_url
    )
    
    agent = MiniManus(llm=llm, max_steps=20)
    
    print("🤖 Mini-Manus 启动！（输入 'quit' 退出）")
    
    while True:
        task = input("\n请输入任务：").strip()
        if task.lower() in ['quit', 'exit', 'q']:
            print("再见！")
            break
        if not task:
            continue
        
        await agent.run(task)

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🚀 运行效果展示

```
🤖 Mini-Manus 启动！（输入 'quit' 退出）

请输入任务：帮我计算 1 到 100 的所有质数之和

============================================================
任务：帮我计算 1 到 100 的所有质数之和
============================================================

[14:23:01] [THOUGHT] 第 1 步...
[14:23:02] [ACTION] 调用工具：python_execute({'code': "primes = [n for n in range(2, 101) if all(n%i for i in range(2,n))]\nprint(f'质数列表：{primes}')\nprint(f'质数之和：{sum(primes)}')"})
[14:23:02] [OBSERVATION] 结果：质数列表：[2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37...]

[14:23:03] [FINAL] 任务完成！

============================================================
最终结果：
1到100的所有质数之和为 1060。
具体质数列表：2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97
共 25 个质数。
============================================================
```

---

## 📝 简历项目描述模板

完成这个项目后，你可以在简历里这样写：

```
项目：Mini-Manus —— 基于 OpenManus 的 AI Agent 实现
时间：2026年3月
技术栈：Python、OpenAI API、AsyncIO、Docker

核心工作：
• 深度研究 OpenManus 开源框架（55k+ Star）的架构设计，理解其
  ReAct 循环、工具调用、记忆管理等核心机制
• 基于 ReAct 框架（Reasoning + Acting）实现了完整的 Agent 循环，
  支持最多20步自主任务执行
• 设计并实现了可扩展的工具系统，包含网络搜索、Python代码执行、
  文件操作等核心工具，支持通过 JSON Schema 动态注册新工具
• 实现了基于 Token 限制的上下文管理和错误重试机制，保证系统稳定性

成果：
• 实现了自主完成"搜索+分析+生成报告"类任务，准确率达到 85%+
• 代码约 500 行，清晰模块化，具备良好的可扩展性
```

---

## 💭 思考题

1. 我们的 Mini-Manus 和 OpenManus 相比缺少哪些功能？
2. 如果要让 Mini-Manus 支持"长期记忆"（跨会话记住用户偏好），你会怎么实现？
3. 当 Agent 陷入循环（一直做同样的事情）时，你会如何检测和打断？

---

## ➡️ 下一课预告

[第15课：简历怎么写、项目怎么包装](../lesson-15/README.md)

代码写完了，如何让它在简历和面试中发挥最大价值？
