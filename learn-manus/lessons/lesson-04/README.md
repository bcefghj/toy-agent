# 第04课：Tool Calling —— AI 的手和脚

> **核心一句话**：Tool Calling（工具调用）是让 LLM 从"只会说话"变成"能干活"的关键技术。

---

## 🤔 问题引入

如果我问 ChatGPT："今天北京的天气怎么样？"

ChatGPT 会说："我没有实时数据，无法告诉你今天的天气。"

但 Manus 会自己去查天气 API，然后告诉你答案。

**区别在哪里？Tool Calling（工具调用）。**

---

## 🔑 Tool Calling 是什么？

**Tool Calling**（也叫 Function Calling）是一种让 LLM 能够：
1. **识别**：什么时候需要用工具
2. **决定**：用哪个工具，传什么参数
3. **触发**：输出结构化的工具调用请求
4. **接收**：得到工具运行的结果后继续推理

重要：**LLM 本身不运行工具**，它只是"说"要调用什么工具，由外部系统（Agent 框架）实际运行工具，然后把结果返回给 LLM。

---

## 📡 工具调用的完整流程

```
用户："北京今天天气怎么样？"
           │
           ▼
      LLM 思考：
      "我需要查天气，有 get_weather 工具"
           │
           ▼
      LLM 输出工具调用请求：
      {
        "tool": "get_weather",
        "parameters": {
          "city": "北京",
          "date": "today"
        }
      }
           │
           ▼
      Agent 框架执行工具：
      调用天气 API → 返回 {"temp": 18, "weather": "晴"}
           │
           ▼
      LLM 接收结果，生成最终回答：
      "北京今天天气晴，气温18度，适合出门~"
           │
           ▼
      输出给用户 ✓
```

---

## 🛠️ 工具的定义格式（JSON Schema）

每个工具都需要告诉 LLM：
- 这个工具叫什么名字
- 这个工具能做什么
- 调用它需要传哪些参数

举个例子，定义一个"搜索工具"：

```json
{
  "name": "web_search",
  "description": "在互联网上搜索信息，返回相关网页的摘要",
  "parameters": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "搜索关键词"
      },
      "num_results": {
        "type": "integer",
        "description": "返回结果数量，默认为5",
        "default": 5
      }
    },
    "required": ["query"]
  }
}
```

LLM 读到这个定义，就知道：
> "啊，我有一个叫 web_search 的工具，需要给它一个搜索词（必填），可以指定返回几条结果（选填）。"

---

## 🗂️ OpenManus 中的工具库

OpenManus 的工具都放在 `app/tool/` 目录下：

```
app/tool/
├── base.py              # 工具基类（所有工具的父类）
├── bash.py              # 执行 Shell 命令
├── browser_use_tool.py  # 控制浏览器
├── create_chat_completion.py  # 调用 LLM
├── file_operators.py    # 文件读写
├── python_execute.py    # 执行 Python 代码
├── search/
│   ├── google_search.py  # Google 搜索
│   └── baidu_search.py   # 百度搜索
└── str_replace_editor.py  # 文本编辑
```

### 看一个真实工具的实现（简化版）

```python
# app/tool/bash.py（简化版）

class Bash(BaseTool):
    name = "bash"
    description = "在系统中执行 Shell 命令，返回命令输出结果"
    
    async def execute(self, command: str) -> str:
        """执行Shell命令并返回输出"""
        result = subprocess.run(
            command, 
            shell=True, 
            capture_output=True, 
            text=True
        )
        return result.stdout or result.stderr
```

---

## 🔄 并行工具调用 vs 串行工具调用

### 串行调用（有依赖关系时）
```
步骤1：搜索苹果股价 → 结果A
步骤2：用结果A计算涨跌幅 → 结果B（依赖步骤1）
步骤3：用结果B生成报告 → 最终结果（依赖步骤2）
```

### 并行调用（相互独立时）
```
同时执行：
├── 搜索苹果股价
├── 搜索谷歌股价
└── 搜索微软股价

所有结果到齐后 → 一起比较分析
```

并行调用大幅减少等待时间！

---

## ⚠️ 工具调用失败怎么办？

这是 Agent 系统中非常重要的设计：

```
工具调用 → 失败（网络超时/API限额/参数错误）
    ↓
把错误信息作为 Observation 返回给 LLM
    ↓
LLM 分析错误原因：
  - "网络超时" → 稍后重试
  - "参数格式错误" → 修正参数再试
  - "API没有这个城市" → 换个搜索方式
    ↓
LLM 决定下一步行动（重试 or 换方案）
```

**错误本身也是信息，LLM 可以从错误中学习和调整。**

---

## 🎯 面试重点：Tool Calling 的原理

> **面试官最喜欢问的问题**：
> "请解释一下 Function Calling / Tool Calling 是怎么实现的？"

**标准答案框架**：

1. **定义阶段**：每个工具用 JSON Schema 定义名称、描述、参数
2. **注入阶段**：在 System Prompt 中把工具描述告诉 LLM
3. **识别阶段**：LLM 判断是否需要调用工具（根据用户意图）
4. **输出阶段**：LLM 输出结构化的工具调用指令（JSON格式）
5. **执行阶段**：Agent 框架解析 JSON，实际运行工具
6. **反馈阶段**：工具结果作为 Observation 返回给 LLM
7. **推理阶段**：LLM 根据结果继续推理，决定下一步

---

## 💻 动手练习：写一个简单的工具

下面是一个最简单的工具定义，不需要运行，只需要读懂：

```python
# 一个获取当前时间的简单工具

def get_current_time(timezone: str = "Asia/Shanghai") -> str:
    """
    工具名称：get_current_time
    功能：获取指定时区的当前时间
    参数：timezone（时区名称，默认上海）
    返回：时间字符串
    """
    from datetime import datetime
    import pytz
    
    tz = pytz.timezone(timezone)
    now = datetime.now(tz)
    return now.strftime("%Y年%m月%d日 %H:%M:%S")

# 如果 LLM 调用这个工具：
# get_current_time(timezone="Asia/Tokyo")
# 返回："2025年03月15日 18:30:00"
```

---

## 💭 思考题

1. 为什么工具描述（description）非常重要？如果描述写得不清楚会发生什么？
2. LLM 如何知道某个问题需要调用工具，哪些问题不需要？
3. 如果工具永远无法执行成功（比如 API 一直报错），Agent 应该怎么处理？

---

## 📝 本课小结

| 概念 | 解释 |
|------|------|
| Tool Calling | 让 LLM 识别需求、触发工具调用的技术机制 |
| JSON Schema | 定义工具的名称、功能、参数的标准格式 |
| 串行调用 | 有依赖关系的工具按顺序执行 |
| 并行调用 | 独立工具同时执行，节省时间 |
| 错误处理 | 错误作为 Observation 返回 LLM，让 LLM 自己决策 |

---

## ➡️ 下一课预告

[第05课：ReAct 框架 —— 思考→行动→观察的循环](../lesson-05/README.md)

工具是手脚，那让手脚运转起来的"神经系统"是什么？就是 ReAct 框架。
