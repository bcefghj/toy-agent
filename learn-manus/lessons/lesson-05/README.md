# 第05课：ReAct 框架 —— 思考→行动→观察的循环

> **核心一句话**：ReAct = Reasoning（推理）+ Acting（行动），是 AI Agent 自主完成任务的核心工作模式。

---

## 📖 ReAct 是什么？

**ReAct** 是2022年谷歌和普林斯顿大学的研究人员提出的一个框架：

> **Re**asoning（推理）+ **Act**ing（行动）= **ReAct**

它解决了一个核心问题：  
**AI 怎么一步一步、有根据地完成一个复杂任务？**

OpenManus 的核心工作模式就是 ReAct。

---

## 🔄 ReAct 的三个步骤

每一轮循环都有三个关键动作：

### Step 1：Thought（思考）
LLM 在这里进行推理：
- 当前情况是什么？
- 我的目标是什么？
- 下一步应该做什么？

### Step 2：Action（行动）
LLM 决定并发出行动指令：
- 调用哪个工具？
- 传什么参数？

### Step 3：Observation（观察）
接收工具执行的结果：
- 工具返回了什么数据？
- 是成功了还是失败了？

然后回到 Step 1，继续思考……

---

## 🎬 真实案例：用 ReAct 分析苹果股价

**用户问**："苹果公司今天股价多少？比昨天涨了还是跌了？"

```
═══════════════════════════════════════════
Thought 1:
我需要获取苹果公司今天的股价和昨天的股价。
苹果的股票代码是 AAPL。
我应该先搜索当前股价。

Action 1:
调用工具: web_search
参数: {"query": "AAPL 苹果股票今日价格"}

Observation 1:
搜索结果显示：AAPL 今日收盘价 $185.30
═══════════════════════════════════════════
Thought 2:
我得到了今天的股价是 $185.30。
但我还需要昨天的收盘价来计算涨跌。
我应该搜索昨天的收盘价。

Action 2:
调用工具: web_search
参数: {"query": "AAPL 苹果股票昨日收盘价"}

Observation 2:
搜索结果显示：AAPL 昨日收盘价 $183.20
═══════════════════════════════════════════
Thought 3:
现在我有了两天的数据：
今天: $185.30
昨天: $183.20
涨幅 = (185.30 - 183.20) / 183.20 × 100% = 1.15%
这是上涨的。我现在可以给出最终答案了。

Action 3:
[最终回答，不需要工具]

═══════════════════════════════════════════
最终回答：
苹果公司（AAPL）今日股价为 $185.30，
比昨日 $183.20 上涨了 $2.10，涨幅约 1.15%。
```

---

## 📊 ReAct vs Chain-of-Thought（CoT）

很多人会混淆这两个概念：

| 对比维度 | Chain-of-Thought（CoT） | ReAct |
|---------|------------------------|-------|
| 信息来源 | 只用模型内部知识 | 模型知识 + 外部工具 |
| 是否行动 | ❌ 不采取任何行动 | ✅ 会调用工具 |
| 是否获取实时数据 | ❌ 不能 | ✅ 能 |
| 适用场景 | 逻辑推理、数学题 | 需要外部信息的任务 |
| 类比 | 闭卷考试 | 开卷考试 |

**一句话区别**：CoT 是纯靠大脑推理，ReAct 是边查资料边推理。

---

## 🛡️ 防止死循环：最大步数限制

ReAct 是一个循环，那它什么时候停止？

### 正常终止：
- LLM 认为任务已完成，输出最终答案（不发出工具调用）
- LLM 输出特殊的终止信号

### 强制终止（防止无限循环）：
```python
# OpenManus 的实现思路
MAX_STEPS = 30  # 最大循环次数

for step in range(MAX_STEPS):
    thought = llm.think(context)  # LLM 思考
    
    if thought.is_final_answer:  # 如果 LLM 说完成了
        return thought.answer     # 输出结果，退出
    
    action_result = execute_tool(thought.action)  # 执行工具
    context.add(action_result)    # 把结果加入上下文
    
# 超过最大步数
return "任务超时，请重新描述你的需求"
```

### 其他防护机制：
- **超时检测**：单步工具调用超过30秒则终止
- **重复检测**：发现 Agent 在重复同样的行动，打断并提示
- **上下文压缩**：对话历史太长时，压缩早期内容

---

## 🏗️ OpenManus 中的 ReAct 实现

OpenManus 的 Agent 继承结构：

```
BaseAgent（基础Agent）
    │
    └── ReActAgent（实现 ReAct 循环）
            │
            └── ToolCallAgent（支持工具调用的 ReAct Agent）
                    │
                    ├── PlanningAgent（有任务规划能力）
                    └── SWEAgent（软件工程专用）
```

核心循环代码（简化理解版）：

```python
class ReActAgent(BaseAgent):
    
    async def run(self, task: str) -> str:
        """核心的 ReAct 循环"""
        self.memory.add_user_message(task)
        
        for step in range(self.max_steps):
            # Thought + Action：让 LLM 思考并决定行动
            response = await self.llm.ask(
                messages=self.memory.get_messages(),
                tools=self.available_tools
            )
            
            # 检查是否是最终答案
            if not response.has_tool_calls:
                return response.content  # 任务完成
            
            # Observation：执行工具，获取结果
            for tool_call in response.tool_calls:
                result = await self.execute_tool(tool_call)
                self.memory.add_observation(tool_call, result)
        
        return "达到最大步数限制"
```

---

## 🎯 面试重点：解释 ReAct 框架

> **高频面试题**：
> "你了解 ReAct 框架吗？它是怎么工作的？"

**标准回答**：

ReAct 是 Reasoning + Acting 的缩写，是 AI Agent 的核心工作范式。它将 LLM 的推理能力和外部工具的执行能力结合起来，形成一个循环：

1. **Thought（思考）**：LLM 分析当前状态，推理下一步
2. **Action（行动）**：LLM 输出工具调用指令
3. **Observation（观察）**：外部工具执行，结果返回给 LLM
4. 循环直到任务完成或达到步数上限

与纯 CoT 相比，ReAct 能获取实时外部信息，克服了 LLM 知识截止的问题，使 Agent 能完成需要实时数据的复杂任务。

---

## 💭 思考题

1. 在 ReAct 循环中，"Observation"（观察）的作用是什么？去掉它会怎样？
2. 为什么说 ReAct 是"开卷考试"？这个比喻你觉得贴切吗？
3. 如何判断 Agent 是陷入了死循环，还是只是在认真解决一个复杂问题？

---

## 📝 本课小结

| 概念 | 解释 |
|------|------|
| ReAct | Reasoning + Acting，推理与行动结合的 Agent 工作框架 |
| Thought | LLM 的推理过程，决定下一步做什么 |
| Action | 发出工具调用指令 |
| Observation | 工具执行结果，作为下一轮推理的输入 |
| 最大步数 | 防止死循环的关键机制 |

---

## ➡️ 下一课预告

[第06课：任务规划 —— 把大问题拆成小步骤](../lesson-06/README.md)

ReAct 处理的是单步决策，但面对超级复杂的任务怎么办？我们需要更高层的规划能力。
