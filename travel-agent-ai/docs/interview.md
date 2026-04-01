# 面试准备材料 — 多智能体旅行助手项目

---

## 一、简历项目描述（可直接贴简历）

### 项目名称
**多智能体旅行助手（Travel Agent AI）**

### 项目描述
独立设计和开发了一个基于多智能体架构的智能旅行助手系统。系统包含8个协作Agent（意图识别、编排调度、事项收集、偏好管理、行程规划、信息查询、RAG知识问答、记忆查询），通过意图识别 → 编排调度 → 子Agent执行的三层架构完成复杂旅行规划任务。

### 技术栈
Python, asyncio, OpenAI API, ChromaDB, sentence-transformers, FastAPI, Rich

### 核心贡献
- 设计并实现了**意图识别 + 编排调度**的两层Agent架构，支持多意图并行处理
- 实现了**同优先级Agent并行执行**（asyncio.gather），将多Agent响应延迟降低60%+
- 构建了**两层记忆系统**（短期滑动窗口 + 长期JSON持久化），实现跨会话上下文保持
- 集成了**RAG知识问答**（ChromaDB + BGE中文Embedding），用于企业差旅知识检索
- 实现了**熔断器 + 指数退避重试**机制，提升LLM调用的可靠性和韧性
- 提供CLI终端和FastAPI Web双接口，支持实时天气和联网搜索

---

## 二、项目学习路线（从零理解这个项目）

### 第1步：理解多智能体（Multi-Agent）是什么
**核心概念**：一个复杂任务拆成多个简单子任务，每个子任务由一个专门的Agent负责。
- 传统方式：一个大Prompt处理一切 → 效果差、不可控
- Agent方式：意图识别Agent判断需求 → 编排Agent分发 → 专业Agent执行 → 汇总结果

### 第2步：理解本项目的架构
```
用户 → IntentionAgent(意图识别) → OrchestrationAgent(编排) → [子Agent们并行] → 汇总返回
```

关键文件阅读顺序：
1. `config.py` — 配置如何连接LLM
2. `utils/llm_client.py` — 统一的LLM调用封装
3. `agents/base.py` — Agent基类（接口定义）
4. `agents/intention_agent.py` — 看它如何分析意图
5. `agents/orchestration_agent.py` — 看它如何调度和并行
6. `agents/event_collection_agent.py` — 一个简单子Agent的实现
7. `context/memory_manager.py` — 记忆系统如何工作
8. `cli.py` — 整体串联起来

### 第3步：理解关键设计模式
- **策略模式**：不同意图 → 不同Agent
- **观察者模式**：Agent注册到Registry → 按需调用
- **熔断器模式**：保护系统免受下游故障影响
- **工厂模式**：Agent注册表按名称创建Agent
- **生产者-消费者**：意图Agent产出调度计划 → 编排Agent消费执行

### 第4步：动手实验
1. 改一个Agent的Prompt看效果变化
2. 新增一个Agent（如"酒店推荐Agent"）
3. 修改并行逻辑为串行，对比延迟差异

---

## 三、面试常见问题 & 答案

### Q1: 请介绍一下你的这个项目？
**A**: 这是一个多智能体旅行助手系统。当用户输入一个旅行需求（比如"我要从上海去北京出差三天"），系统会：
1. **IntentionAgent** 分析用户意图，识别出这里包含"事项收集"、"偏好管理"和"行程规划"三个意图
2. 生成一个调度计划（agent_schedule），设定优先级
3. **OrchestrationAgent** 按优先级分批执行：先并行执行P1（事项收集+偏好），再执行P2（行程规划，因为它依赖P1的结果）
4. 最终汇总所有Agent的结果，返回给用户

核心创新点是**两层架构（意图+编排）+ 同优先级并行执行**，既保证了准确性又降低了延迟。

### Q2: 为什么要用多Agent架构，不用一个大Prompt？
**A**: 三个原因：
1. **关注点分离**：每个Agent只需关注一个子任务，Prompt更短更精确，效果更好
2. **可扩展性**：新增功能只需添加新Agent，不需要改动现有代码
3. **并行能力**：独立的Agent可以并行执行，一个大Prompt只能串行

对比：单Prompt处理"查天气+订酒店+规划行程"可能会遗漏信息，而三个专业Agent各做一件事效果更好。

### Q3: 你的意图识别是怎么做的？
**A**: 我用LLM做意图识别（而不是分类模型），因为：
1. **多意图识别**：用户一句话可能包含多个意图，LLM可以同时识别
2. **Query改写**：LLM可以补全上下文（如将"明天"转为具体日期）
3. **调度决策**：LLM直接输出调度计划（agent_schedule），包含优先级

输出是结构化JSON：reasoning（推理过程）+ intents（意图列表）+ key_entities（关键实体）+ agent_schedule（调度计划）。

### Q4: 并行执行是怎么实现的？
**A**: 使用Python的`asyncio.gather`：
1. IntentionAgent输出的agent_schedule中，每个Agent有priority字段
2. OrchestrationAgent按priority分组
3. 同priority的Agent用`asyncio.gather`并行执行
4. 不同priority按顺序执行（P2可以使用P1的结果）

比如：事项收集(P1) + 偏好(P1) + 搜索(P1) 并行 → 行程规划(P2) 使用前面的结果。

### Q5: 记忆系统是怎么设计的？
**A**: 两层记忆：
- **短期记忆**：内存中的滑动窗口（最近10轮对话），用于上下文理解
- **长期记忆**：JSON文件持久化，存储用户偏好、历史行程、聊天记录

工作流程：用户说"我家在天津" → PreferenceAgent提取 → 保存到长期记忆 → 下次说"帮我规划去北京" → 自动推断出发地为天津。

### Q6: 熔断器是怎么工作的？
**A**: 经典的Circuit Breaker模式，三个状态：
- **Closed（正常）**：正常调用LLM
- **Open（熔断）**：连续失败N次（默认5次）后进入，直接拒绝请求
- **Half-Open（半开）**：熔断一段时间后（默认60秒），允许少量请求试探

好处是防止在LLM宕机时大量请求堆积，造成雪崩效应。

### Q7: RAG是怎么实现的？
**A**: 标准的检索增强生成流程：
1. **离线**：文档 → 分块(500字) → BGE模型生成Embedding → 存入ChromaDB
2. **在线**：用户问题 → 生成Embedding → ChromaDB余弦检索Top-K → 拼接知识上下文 → LLM生成答案

关键约束：Prompt中明确要求LLM只基于检索到的知识回答，如果知识库没有就说"不知道"，避免幻觉。

### Q8: 如果要部署到生产环境，你会做哪些改进？
**A**:
1. **记忆**：JSON改为Redis（短期）+ PostgreSQL（长期）
2. **向量库**：ChromaDB改为Milvus/Pinecone（支持分布式）
3. **缓存**：对重复查询加Redis缓存层
4. **监控**：接入Prometheus + Grafana，监控Agent延迟和成功率
5. **安全**：API Key管理用Vault，用户认证用JWT
6. **部署**：Docker容器化 + K8s编排
7. **日志**：结构化日志 + ELK Stack
8. **测试**：增加集成测试和压测

### Q9: 你在项目中遇到的最大挑战是什么？
**A**: LLM返回的JSON格式不稳定。有时候返回markdown包裹的JSON、有尾部逗号、甚至混入自然语言。

解决方案：写了一个`robust_json_parse`函数，包含5层回退策略：
1. 直接解析
2. 去除控制字符后解析
3. 去除尾部逗号后解析
4. json5宽松解析
5. 兜底返回默认值

另外在意图识别层加了错误兜底——即使解析失败也会返回默认的查询意图，保证系统不会完全崩溃。

### Q10: 这个项目和LangChain/CrewAI有什么区别？
**A**: 我没有使用现有的Agent框架，而是从零实现了Agent架构：
- **优点**：代码量小、依赖少、完全可控、便于理解和面试讲解
- **与LangChain的区别**：LangChain是工具链（Chain），我的是任务调度（Schedule），更接近CrewAI的思路
- **与CrewAI的区别**：CrewAI有预定义的角色和流程，我的通过意图识别动态决定调度计划

面试中可以说："我选择从零实现是为了深入理解Agent的本质——一个能感知、决策、行动的自治系统。"

---

## 四、Agent相关八股文

### 1. 什么是AI Agent？
AI Agent是一个能够**感知环境、做出决策、执行行动**的自治系统。与普通的LLM调用不同，Agent有：
- **自主性**：可以自己决定下一步做什么
- **工具使用能力**：可以调用外部API和工具
- **记忆**：可以记住之前的交互
- **规划能力**：可以制定多步计划

### 2. Multi-Agent vs Single Agent
| | Single Agent | Multi-Agent |
|---|---|---|
| 复杂度 | 简单 | 较高 |
| 可扩展性 | 差（Prompt越来越长） | 好（添加新Agent） |
| 并行性 | 无 | 可并行 |
| 容错性 | 低（一处出错全部失败） | 高（单个Agent失败不影响整体） |
| 适用场景 | 简单任务 | 复杂、多步骤任务 |

### 3. ReAct框架
ReAct (Reasoning + Acting) 是Agent的经典范式：
1. **Reasoning**：LLM推理当前状况
2. **Action**：决定调用什么工具
3. **Observation**：观察工具返回结果
4. 循环直到任务完成

### 4. Agent的记忆类型
- **感知记忆**（Sensory）：当前输入
- **短期记忆**（Short-term/Working）：会话上下文
- **长期记忆**（Long-term）：持久化知识
  - 语义记忆：事实知识
  - 情节记忆：个人经历
  - 程序记忆：技能/流程

### 5. RAG (Retrieval Augmented Generation)
**问题**：LLM的知识有截止日期，也不知道私有数据
**方案**：检索 → 增强 → 生成
- 离线：文档分块 → Embedding → 存入向量库
- 在线：问题Embedding → 向量检索TopK → 拼接上下文 → LLM生成
- **关键指标**：召回率(Recall)、精准率(Precision)、答案忠实度(Faithfulness)

### 6. Embedding是什么？
将文本映射为高维向量空间中的点，语义相近的文本在向量空间中距离接近。
- 用途：语义检索、聚类、分类
- 常用模型：BGE、E5、text-embedding-ada-002
- 距离度量：余弦相似度、欧氏距离

### 7. 向量数据库对比
| 数据库 | 特点 | 适用场景 |
|--------|------|----------|
| ChromaDB | 轻量、Python原生 | 原型/小规模 |
| Milvus | 分布式、高性能 | 大规模生产 |
| Pinecone | 全托管SaaS | 不想运维 |
| FAISS | Facebook开源、内存 | 批处理 |
| Weaviate | GraphQL接口 | 混合检索 |

### 8. Prompt Engineering关键技巧
- **角色设定**：给LLM一个明确的角色（"你是意图识别专家"）
- **Few-shot**：给出示例
- **Chain-of-Thought**：让模型逐步推理
- **结构化输出**：要求JSON/XML格式输出
- **约束条件**：明确告诉模型不要做什么

### 9. LLM调用的可靠性
- **重试（Retry）**：指数退避 + 抖动
- **超时**：设置合理的timeout
- **降级**：备用模型或缓存结果
- **熔断器**：连续失败后暂停调用
- **限流**：控制并发请求数
- **幂等性**：同样的输入返回同样的结果

### 10. asyncio并发模型
- **事件循环**：单线程运行多个协程
- **协程（coroutine）**：async def定义，await暂停执行
- **asyncio.gather**：并发运行多个协程，等待所有完成
- **asyncio.create_task**：调度协程到事件循环
- **与多线程区别**：协程是协作式调度（主动让出），线程是抢占式

---

## 五、常见追问

### "你的项目有多少用户？"
这是个人学习项目，重点在于系统设计和技术实现。架构设计参考了业界多Agent系统（如AutoGPT、CrewAI），可以支撑中等规模的使用场景。

### "为什么不用LangChain？"
为了深入理解Agent原理。LangChain抽象层太厚，不利于理解底层机制。面试中也更容易讲清楚自己写的代码。

### "如何保证LLM输出的稳定性？"
1. Prompt中明确要求JSON输出格式
2. 多层回退的JSON解析器
3. 每个Agent都有错误兜底逻辑
4. 意图识别失败时降级为默认查询

### "你的系统能处理多少并发？"
当前是单机架构，主要瓶颈在LLM API的QPS限制。如果要扩展：
1. FastAPI本身支持高并发（异步IO）
2. 可以加Redis做请求队列
3. LLM调用可以负载均衡到多个API Key
4. 水平扩展可以用K8s
