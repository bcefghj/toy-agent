# 第10课：读懂 OpenManus 源码结构

> **核心一句话**：知道每行代码在哪里、做什么——这是你能在面试中自信说"我深度研究过这个项目"的基础。

---

## 📁 项目整体结构

```
OpenManus/
├── main.py                    # 🚪 入口文件（从这里开始跑）
├── requirements.txt           # 📦 依赖列表
├── config/
│   ├── config.example.toml    # 📋 配置文件模板
│   └── config.toml            # ⚙️ 你的实际配置（自己创建）
│
├── app/                       # 🏠 核心代码目录
│   ├── agent/                 # 🤖 Agent 实现
│   │   ├── base.py            # 所有 Agent 的基类
│   │   ├── react.py           # ReAct Agent
│   │   ├── toolcall.py        # 工具调用 Agent
│   │   ├── planning.py        # 规划 Agent（任务分解）
│   │   ├── swe.py             # 软件工程 Agent
│   │   └── manus.py           # 最终的 Manus Agent！
│   │
│   ├── tool/                  # 🛠️ 工具库
│   │   ├── base.py            # 工具基类
│   │   ├── bash.py            # 执行 Shell 命令
│   │   ├── browser_use_tool.py # 浏览器控制
│   │   ├── python_execute.py  # Python 代码执行
│   │   ├── file_operators.py  # 文件读写
│   │   └── search/            # 搜索工具
│   │       ├── google_search.py
│   │       └── baidu_search.py
│   │
│   ├── flow/                  # 🔄 工作流（多 Agent 协作）
│   │   ├── base.py
│   │   └── planning.py
│   │
│   ├── llm.py                 # 🧠 LLM 接口（统一调用各家模型）
│   ├── memory.py              # 💾 记忆管理
│   ├── prompt/                # 📝 提示词模板
│   └── config.py              # 📋 配置读取
│
└── workspace/                 # 📂 Agent 工作目录（输出文件放这里）
```

---

## 🚪 从入口文件开始：main.py

```python
# main.py（简化版，帮助理解）

from app.agent.manus import Manus

async def main():
    # 创建 Manus Agent 实例
    agent = Manus()
    
    # 等待用户输入任务
    task = input("Enter your task: ")
    
    # 让 Agent 执行任务
    result = await agent.run(task)
    
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

**核心流程**：创建 Agent → 输入任务 → Agent 自主执行 → 输出结果

---

## 🤖 Agent 层级结构

这是 OpenManus 最重要的设计，理解这个你就理解了整个项目：

```
BaseAgent（基础 Agent）
    │ 
    │ 定义：状态管理、记忆、基本运行循环
    │
    └── ReActAgent（ReAct Agent）
            │
            │ 添加：ReAct 循环逻辑
            │
            └── ToolCallAgent（工具调用 Agent）
                    │
                    │ 添加：工具注册、工具调用、结果处理
                    │
                    ├── PlanningAgent（规划 Agent）
                    │       添加：任务分解、todo.md 管理
                    │
                    ├── SWEAgent（软件工程 Agent）
                    │       添加：代码生成、测试专用工具
                    │
                    └── Manus（终极 Agent）
                            集大成者：整合所有能力
```

### 各层做什么

**BaseAgent**：
```python
class BaseAgent:
    name: str           # Agent 名字
    llm: LLM            # 大脑（语言模型）
    memory: Memory      # 记忆
    state: AgentState   # 当前状态（IDLE/RUNNING/FINISHED/ERROR）
    max_steps: int      # 最大循环步数
    
    async def run(self, task: str) -> str:
        """子类来实现具体的运行逻辑"""
        raise NotImplementedError
```

**ReActAgent**：
```python
class ReActAgent(BaseAgent):
    
    async def run(self, task: str) -> str:
        self.state = AgentState.RUNNING
        
        for step in range(self.max_steps):
            # 1. 思考和行动（Thought + Action）
            response = await self.think_and_act()
            
            # 2. 判断是否完成
            if self.is_finished(response):
                self.state = AgentState.FINISHED
                return response.content
        
        return "达到最大步数"
```

---

## 🛠️ 工具层：app/tool/

每个工具都是一个类，继承自 `BaseTool`：

```python
# app/tool/base.py
class BaseTool:
    name: str              # 工具名（LLM 用这个识别工具）
    description: str       # 工具描述（告诉 LLM 什么时候用）
    
    async def execute(self, **kwargs) -> str:
        """执行工具，返回结果"""
        raise NotImplementedError
    
    def to_param(self) -> dict:
        """生成 JSON Schema 格式的工具描述"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.get_parameters_schema()
        }
```

**实际工具示例（Python执行器）**：
```python
# app/tool/python_execute.py（简化版）
class PythonExecute(BaseTool):
    name = "python_execute"
    description = "执行Python代码，返回输出结果。用于数据分析、计算、文件处理等。"
    
    async def execute(self, code: str) -> str:
        """在安全沙箱中执行 Python 代码"""
        # 创建临时文件
        with tempfile.NamedTemporaryFile(suffix='.py', mode='w') as f:
            f.write(code)
            f.flush()
            
            # 执行代码
            result = subprocess.run(
                ['python', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
        
        return result.stdout or result.stderr
```

---

## 🧠 LLM 接口：app/llm.py

`llm.py` 是一个统一接口，让 OpenManus 能对接不同的 LLM（OpenAI、Claude、DeepSeek……）：

```python
# app/llm.py（简化版）
class LLM:
    
    def __init__(self, config: LLMConfig):
        # 根据配置创建客户端
        self.client = openai.AsyncOpenAI(
            api_key=config.api_key,
            base_url=config.base_url
        )
        self.model = config.model
    
    async def ask(
        self, 
        messages: list,          # 对话历史
        tools: list = None,      # 可用工具列表
    ) -> LLMResponse:
        """调用 LLM，返回响应"""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tools,
            max_tokens=self.config.max_tokens,
        )
        return self.parse_response(response)
```

**为什么要封装？**  
这样如果你想换成 Claude 或 DeepSeek，只需要改 `config.toml`，不需要改核心代码。

---

## 💾 记忆管理：app/memory.py

```python
# app/memory.py（简化版）
class Memory:
    def __init__(self):
        self.messages: list = []  # 对话历史（短期记忆）
    
    def add_message(self, role: str, content: str):
        """添加一条消息到历史"""
        self.messages.append({
            "role": role,      # "user" / "assistant" / "tool"
            "content": content
        })
    
    def get_messages(self) -> list:
        """获取所有对话历史"""
        return self.messages
    
    def clear(self):
        """清空记忆"""
        self.messages = []
```

---

## 📝 Prompt 设计：app/prompt/

提示词是 AI Agent 最重要的"软件"之一：

```python
# app/prompt/manus.py（示意）

SYSTEM_PROMPT = """
你是 Manus，一个强大的 AI 助手。

你拥有以下工具：
- web_search: 搜索互联网信息
- python_execute: 执行Python代码
- browser_use: 控制浏览器
- file_operators: 读写文件

工作原则：
1. 仔细理解用户需求
2. 将复杂任务拆分成小步骤
3. 合理选择工具解决问题
4. 如果失败，分析原因并调整策略
5. 确保输出结果完整准确
"""
```

---

## 🗺️ 数据流向图

理解数据在系统中如何流动：

```
用户输入任务
    │
    ▼
main.py → Manus Agent
    │
    ▼
Memory: 存储用户消息
    │
    ▼
LLM: 调用语言模型（传入消息+工具列表）
    │
    ▼
解析 LLM 响应：
  ├── 工具调用？→ 找到对应Tool → 执行 → 结果存入Memory → 回LLM
  └── 最终答案？→ 输出给用户
```

---

## 🔍 快速定位重要代码

| 你想了解 | 看这个文件 |
|---------|-----------|
| Agent 的核心循环 | `app/agent/react.py` |
| 工具是如何调用的 | `app/agent/toolcall.py` |
| 任务规划如何工作 | `app/agent/planning.py` |
| 所有可用工具 | `app/tool/` 目录 |
| LLM 是如何调用的 | `app/llm.py` |
| Prompt 是怎么写的 | `app/prompt/` 目录 |

---

## 💭 思考题

1. 为什么要设计 BaseAgent → ReActAgent → ToolCallAgent 这样的继承链，而不是直接写一个大类？
2. `llm.py` 封装了 LLM 调用接口，这种设计有什么好处？
3. 如果你想给 OpenManus 添加一个"发送邮件"的工具，你会在哪个文件夹里创建文件？

---

## 📝 本课小结

| 目录/文件 | 作用 |
|---------|------|
| `main.py` | 程序入口，创建Agent并接受用户输入 |
| `app/agent/` | 各种Agent实现，有继承层级 |
| `app/tool/` | 工具库，每个工具一个文件 |
| `app/llm.py` | LLM统一接口，对接不同模型 |
| `app/memory.py` | 记忆管理，维护对话历史 |
| `app/prompt/` | 提示词模板 |

---

## ➡️ 下一课预告

[第11课：给你的 Agent 加一个新工具](../lesson-11/README.md)

读懂了代码，下一步是**动手改代码**——给 OpenManus 添加一个你自己设计的新工具。这是简历上最有说服力的内容。
