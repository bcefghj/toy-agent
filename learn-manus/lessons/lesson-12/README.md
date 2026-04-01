# 第12课：多 Agent 协作 —— 让 AI 们分工合作

> **核心一句话**：一个人搞不定的任务，让一支团队来做——Multi-Agent 就是 AI 的团队协作模式。

---

## 🤔 为什么需要多 Agent？

**单 Agent 的局限**：

想象让一个人同时做：
- 搜索所有竞品信息
- 分析财务数据
- 撰写报告
- 制作 PPT

一个人做效率很低，而且容易出错。

**Multi-Agent 的优势**：

```
主 Agent（项目经理）
    │
    ├── Search Agent（专职搜索）
    │       ↓ 负责搜索所有竞品信息
    │
    ├── Analysis Agent（专职分析）  
    │       ↓ 专门处理财务数据分析
    │
    ├── Writing Agent（专职写作）
    │       ↓ 生成报告和文案
    │
    └── Design Agent（专职设计）
            ↓ 制作可视化图表和PPT
```

**分工协作，并行执行，专业专注。**

---

## 🏗️ 两种主流 Multi-Agent 架构

### 架构一：Supervisor（中心化）

```
用户
 ↓
Supervisor Agent（主管/调度员）
 ├── 接收任务
 ├── 任务分解
 ├── 分配给子 Agent
 └── 汇总结果
     ↙    ↓    ↘
Sub-A  Sub-B  Sub-C
（各自完成子任务）
```

**优点**：逻辑清晰，易于控制和调试  
**缺点**：Supervisor 可能成为瓶颈

### 架构二：去中心化（黑板系统）

```
Agent-A ←──→ 黑板（共享状态）←──→ Agent-B
                    ↕
                 Agent-C
```

所有 Agent 都从"黑板"（共享内存/消息队列）读取任务和写入结果，互相协调。

**优点**：灵活，扩展性强  
**缺点**：调试复杂，容易出现冲突

---

## 🔧 OpenManus 中的 Multi-Agent：Flow 系统

OpenManus 用 **Flow（工作流）** 来管理多 Agent 协作：

```
app/flow/
├── base.py          # Flow 基类
└── planning.py      # 规划型工作流
```

### PlanningFlow 的工作方式

```python
# app/flow/planning.py（简化理解版）

class PlanningFlow(BaseFlow):
    """
    规划型工作流：
    1. 规划 Agent 制定总体计划
    2. 根据步骤类型，分配给不同的专业 Agent
    3. 汇总结果
    """
    
    planning_agent: PlanningAgent   # 负责规划
    executor_agents: dict           # 各类执行 Agent
    
    async def execute(self, task: str) -> str:
        # 第一步：规划 Agent 生成计划
        plan = await self.planning_agent.create_plan(task)
        
        # 第二步：按计划执行
        results = []
        for step in plan.steps:
            # 根据步骤类型选择合适的 Agent
            agent = self.select_agent(step.type)
            
            # 执行步骤
            result = await agent.execute(step)
            results.append(result)
        
        # 第三步：汇总结果
        return await self.summarize(results)
    
    def select_agent(self, step_type: str):
        """根据任务类型选择专业 Agent"""
        agent_map = {
            "search": self.executor_agents["search"],
            "code": self.executor_agents["code"],
            "browser": self.executor_agents["browser"],
        }
        return agent_map.get(step_type, self.executor_agents["default"])
```

---

## 💬 Agent 之间如何通信？

Agent 之间通信的方式：

### 方式一：共享内存（简单）

```python
# 简单的共享状态
class SharedState:
    def __init__(self):
        self.data = {}
    
    def write(self, key: str, value):
        self.data[key] = value
    
    def read(self, key: str):
        return self.data.get(key)

# Agent A 写入
state.write("search_results", ["结果1", "结果2"])

# Agent B 读取
results = state.read("search_results")
```

### 方式二：消息传递

```python
# Agent 间通过消息队列通信
class MessageBus:
    async def publish(self, topic: str, message: str):
        """发布消息"""
        await self.queue.put((topic, message))
    
    async def subscribe(self, topic: str) -> str:
        """订阅消息"""
        while True:
            msg_topic, message = await self.queue.get()
            if msg_topic == topic:
                return message
```

---

## ⚠️ Multi-Agent 的常见问题

### 问题一：Agent 之间冲突

两个 Agent 同时修改同一个文件：

```
Agent A: 我要写入 report.md...
Agent B: 我也要写入 report.md...
结果：文件内容混乱！
```

**解决方案**：文件锁 / 任务分配时避免重叠

### 问题二：无限等待

Agent A 等待 Agent B 的结果，Agent B 又在等待 Agent A：

```
Agent A: 等待B的分析结果...
Agent B: 等待A的搜索结果...
结果：死锁！
```

**解决方案**：超时机制 + 明确的任务依赖图

### 问题三：责任归属不清

任务失败了，不知道是哪个 Agent 出的问题：

**解决方案**：每个 Agent 都记录详细日志，Supervisor 汇总追踪

---

## 🎯 Manus 的多 Agent 架构

Manus 本身就是一个多 Agent 系统：

```
Manus 主 Agent（Orchestrator）
    │ 接收用户任务，总体规划
    │
    ├── Search Sub-Agent
    │   专职：网页搜索、信息提取
    │   工具：web_search, browser_use
    │
    ├── Code Sub-Agent  
    │   专职：代码编写和执行
    │   工具：python_execute, bash
    │
    └── Computer Use Sub-Agent
        专职：桌面操作、文件管理
        工具：bash, file_operators
```

每个 Sub-Agent 都有自己专门的工具集和 Prompt，更专业，更高效。

---

## 🎯 面试重点

> **面试题**：Multi-Agent 系统相比单 Agent 有什么优势？如何处理 Agent 间的协调问题？

**优势**：
1. **并行执行**：独立子任务可以同时进行，大幅提速
2. **专业分工**：每个 Agent 专注特定能力，准确性更高
3. **可扩展性**：需要新能力，添加新 Agent 即可
4. **故障隔离**：一个 Agent 出错不影响其他 Agent

**协调方式**：
1. Supervisor 模式（中心调度）
2. 黑板共享状态
3. 消息总线
4. 明确的任务依赖图，避免冲突和死锁

---

## 💭 思考题

1. Supervisor 模式和去中心化模式，你认为哪种在实际生产环境中更常用？为什么？
2. 如果你要开发一个"自动写论文"的系统，你会设计哪些 Sub-Agent？每个负责什么？
3. 当一个 Sub-Agent 失败了，Supervisor 应该如何处理？直接报错还是尝试恢复？

---

## 📝 本课小结

| 概念 | 解释 |
|------|------|
| Multi-Agent | 多个 AI 协作完成复杂任务 |
| Supervisor | 中心化调度，一个主管分配任务 |
| 去中心化 | 通过共享黑板/消息队列协调 |
| Flow | OpenManus 中管理多 Agent 的工作流系统 |
| 常见问题 | 冲突、死锁、责任归属不清 |

---

## ➡️ 下一课预告

[第13课：安全与边界 —— 防止 AI 出错](../lesson-13/README.md)

AI Agent 能做很多事，但也可能做错事。如何给它加上"安全锁"？
