# L10 — Agent 架构：工具循环是怎么运作的

> **核心口号**：*"理解 Agent Loop，你就理解了所有 AI Agent 的本质。"*

---

## 这节课为什么重要？

面试官问的最多的深度问题：
> "Codex 是怎么工作的？能解释一下它的内部机制吗？"

很多人用了 Codex 但说不清楚原理，这是你的差异化机会。

---

## Agent Loop：核心架构

```python
# 这是所有 AI Agent（包括 Codex）的核心模式
def agent_loop(user_message):
    messages = [{"role": "user", "content": user_message}]
    
    while True:
        # 1. 调用 LLM（OpenAI 模型）
        response = openai.chat.completions.create(
            model="codex-mini-latest",
            messages=messages,
            tools=AVAILABLE_TOOLS,  # 告诉 LLM 有哪些工具可用
        )
        
        # 2. 模型决定：回答用户 还是 使用工具？
        if response.choices[0].finish_reason == "stop":
            # 模型认为任务完成了，直接回答
            return response.choices[0].message.content
        
        elif response.choices[0].finish_reason == "tool_calls":
            # 模型要使用工具
            tool_calls = response.choices[0].message.tool_calls
            
            # 3. 执行工具（本地执行！）
            tool_results = []
            for tool_call in tool_calls:
                result = execute_tool(
                    name=tool_call.function.name,
                    args=tool_call.function.arguments
                )
                tool_results.append({
                    "tool_call_id": tool_call.id,
                    "content": result
                })
            
            # 4. 把工具结果加入对话历史
            messages.append(response.choices[0].message)  # AI 的决定
            messages.append({
                "role": "tool",
                "content": tool_results
            })
            
            # 5. 回到步骤 1，继续循环
            # 模型看到工具执行结果后，决定下一步怎么做
```

---

## Codex 的工具集

Codex 内置了这些工具（模型可以调用它们）：

```python
AVAILABLE_TOOLS = [
    {
        "name": "read_file",
        "description": "读取文件内容",
        "parameters": {"path": "string"}
    },
    {
        "name": "write_file", 
        "description": "写入或修改文件",
        "parameters": {"path": "string", "content": "string"}
    },
    {
        "name": "run_command",
        "description": "执行 Shell 命令",
        "parameters": {"command": "string"}
    },
    {
        "name": "list_directory",
        "description": "列出目录内容",
        "parameters": {"path": "string"}
    },
    {
        "name": "search_files",
        "description": "在文件中搜索内容",
        "parameters": {"pattern": "string", "path": "string"}
    },
    # ... 更多工具
]
```

---

## 一个完整的例子：逐步拆解

```
用户：帮我给 user.py 里的 get_user 函数写单元测试

═══════════════ Loop 第 1 轮 ═══════════════

模型收到任务：
  → 我需要先读取 user.py，看看 get_user 函数是什么

模型调用工具：
  read_file(path="src/models/user.py")

工具执行结果（本地读取文件）：
  "def get_user(user_id: int) -> Optional[User]:
       return db.session.query(User).filter(User.id == user_id).first()"

═══════════════ Loop 第 2 轮 ═══════════════

模型看到函数代码：
  → 我还需要看看现有的测试文件风格

模型调用工具：
  list_directory(path="tests/")

工具执行结果：
  ["test_auth.py", "test_product.py", "conftest.py"]

═══════════════ Loop 第 3 轮 ═══════════════

模型：
  → 让我看看 conftest.py，了解测试配置

模型调用工具：
  read_file(path="tests/conftest.py")

工具执行结果：
  "# conftest.py
   @pytest.fixture
   def db_session():
       ..."

═══════════════ Loop 第 4 轮 ═══════════════

模型：
  → 好，我现在理解了函数和测试风格
  → 开始写测试文件

模型调用工具：
  write_file(
    path="tests/test_user.py",
    content="
import pytest
from src.models.user import get_user

def test_get_user_success(db_session):
    # 测试正常查询
    ...

def test_get_user_not_found(db_session):
    # 测试用户不存在的情况
    ...
    "
  )

═══════════════ Loop 第 5 轮 ═══════════════

模型：
  → 文件写好了，运行一下测试确认没问题

模型调用工具：
  run_command(command="pytest tests/test_user.py -v")

工具执行结果：
  "PASSED tests/test_user.py::test_get_user_success
   PASSED tests/test_user.py::test_get_user_not_found
   2 passed in 0.5s"

═══════════════ 任务完成 ═══════════════

模型：
  → 测试通过，finish_reason = "stop"
  → 返回最终回答给用户："已为 get_user 函数创建了 2 个测试用例..."
```

---

## 关键洞察：谁做决定？

```
┌──────────────────────────────────────────┐
│  模型（AI）做决定：                      │
│  ├── 需要调用哪个工具                    │
│  ├── 工具的参数是什么                    │
│  ├── 看到结果后下一步做什么              │
│  └── 任务什么时候算完成                  │
│                                          │
│  Harness（Codex CLI 代码）负责：        │
│  ├── 执行模型选择的工具                  │
│  ├── 管理对话历史（messages）            │
│  ├── 控制安全权限                        │
│  └── 处理错误和异常                      │
└──────────────────────────────────────────┘

结论：智能在模型里，代码只是执行环境
      这就是"The model is the agent"的含义
```

---

## 面试题

1. **解释 Codex 的 Agent Loop 工作原理。**
   > 循环执行：① 调用 LLM，传入对话历史和可用工具列表 ② 模型决定是回答还是调用工具 ③ 如果调用工具，本地执行工具 ④ 把工具结果加入对话历史 ⑤ 重复，直到模型认为任务完成。

2. **为什么说"模型是 Agent，代码只是 Harness"？**
   > 所有的决策（调用哪个工具、怎么处理结果、任务何时完成）都由 LLM 模型做出；Codex CLI 的代码只是提供执行环境——执行工具、管理上下文、控制权限。智能在模型里，代码是让智能发挥作用的"车辆"。

3. **Codex 的工具是如何工作的？**
   > 工具是预先定义好的函数，每个工具有名称、描述和参数 Schema。LLM 在系统提示中获知所有可用工具，当它决定调用工具时，输出结构化的工具调用请求；Codex CLI 解析这个请求，执行对应函数，把结果返回给 LLM。

4. **如果工具执行失败（比如文件不存在），Codex 会怎么处理？**
   > 失败信息（错误消息）作为工具调用结果返回给模型，模型会根据错误信息调整策略——可能是尝试另一个路径，或者询问用户，或者在报错中说明无法完成该任务。

---

## 本课小结

```
✅ Agent Loop = 调用LLM → 工具调用 → 执行 → 加入历史 → 循环
✅ 模型做决策，Harness 执行——这是所有 AI Agent 的本质
✅ 工具 = 预定义函数（read/write/run_command 等）
✅ messages 数组 = Agent 的"记忆"，每轮都追加
✅ finish_reason = "stop" 时循环结束
✅ 工具失败 → 错误信息返回给模型 → 模型调整策略
```

---

➡️ 下一课：[L11 — 上下文管理：200k token 如何用好](./L11-context-management.md)
