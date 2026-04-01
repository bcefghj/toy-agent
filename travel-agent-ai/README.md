# ✈️ Travel Agent AI — 多智能体旅行助手

一个基于 **多智能体架构** 的智能旅行助手系统，支持行程规划、实时信息查询、企业知识问答、用户偏好学习和记忆管理。

## 🏗️ 架构设计

```
用户输入
  │
  ▼
┌─────────────────┐
│ IntentionAgent   │ ← 意图识别 + 多意图分类 + Query改写
│ (意图识别层)      │
└────────┬────────┘
         │ agent_schedule (调度计划)
         ▼
┌─────────────────┐
│OrchestrationAgent│ ← 按优先级分批并行调度子Agent
│ (编排调度层)      │
└────────┬────────┘
         │
    ┌────┼────┬────────┬──────────┬──────────┐
    ▼    ▼    ▼        ▼          ▼          ▼
┌──────┐┌──────┐┌──────────┐┌──────────┐┌────────┐┌──────────┐
│Event ││Pref  ││InfoQuery ││RAG       ││Memory  ││Itinerary │
│Coll. ││Agent ││Agent     ││Knowledge ││Query   ││Planning  │
│事项   ││偏好   ││信息查询   ││知识库     ││记忆查询 ││行程规划   │
└──────┘└──────┘└──────────┘└──────────┘└────────┘└──────────┘
   P1      P1       P1          P1          P1        P2
                                                  (依赖P1结果)
```

### 核心特性

| 特性 | 说明 |
|------|------|
| **多智能体协作** | 6个专业子Agent + 意图识别 + 编排调度，共8个Agent |
| **同优先级并行** | Priority 1的Agent使用asyncio.gather并行执行 |
| **两层记忆系统** | 短期记忆（会话级滑动窗口）+ 长期记忆（JSON持久化） |
| **RAG知识问答** | ChromaDB向量库 + BGE中文Embedding + LLM生成答案 |
| **熔断 & 重试** | Circuit Breaker + 指数退避重试，防止级联失败 |
| **多接口** | CLI终端 + FastAPI Web API + 前端界面 |
| **LLM无关** | OpenAI兼容API，支持MiniMax/GPT/Qwen等 |

## 🚀 快速开始

### 1. 安装

```bash
git clone https://github.com/bcefghj/travel-agent-ai.git
cd travel-agent-ai
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 配置

```bash
cp .env.example .env
# 编辑 .env 填入你的 LLM API Key
```

### 3. 初始化知识库（可选）

```bash
python tools/init_knowledge_base.py
```

### 4. 运行

**CLI 模式：**
```bash
python cli.py
```

**Web 模式：**
```bash
python -m web.app
# 访问 http://localhost:8000
```

**健康检查：**
```bash
python cli.py health
```

## 📁 项目结构

```
travel-agent-ai/
├── agents/                    # 智能体模块
│   ├── base.py               # Agent抽象基类
│   ├── intention_agent.py    # 意图识别Agent
│   ├── orchestration_agent.py# 编排调度Agent
│   ├── event_collection_agent.py  # 事项收集
│   ├── preference_agent.py   # 偏好管理
│   ├── itinerary_agent.py    # 行程规划
│   ├── info_query_agent.py   # 信息查询（天气/搜索）
│   ├── rag_agent.py          # RAG知识库问答
│   └── memory_query_agent.py # 记忆查询
├── context/                   # 记忆系统
│   ├── short_term_memory.py  # 短期记忆（滑动窗口）
│   ├── long_term_memory.py   # 长期记忆（JSON持久化）
│   └── memory_manager.py     # 统一记忆管理器
├── utils/                     # 工具模块
│   ├── llm_client.py         # 统一LLM客户端（OpenAI兼容）
│   ├── circuit_breaker.py    # 熔断器
│   ├── resilience.py         # 重试退避
│   └── json_parser.py        # 鲁棒JSON解析
├── web/                       # Web界面
│   ├── app.py                # FastAPI后端
│   └── index.html            # 前端页面
├── tools/                     # 工具脚本
│   └── init_knowledge_base.py # 知识库初始化
├── data/
│   ├── memory/               # 用户长期记忆存储
│   └── knowledge_base/       # RAG知识库
│       └── documents/        # 原始文档
├── tests/                     # 测试
│   └── test_agents.py
├── docs/                      # 文档
│   └── interview.md          # 面试准备材料
├── config.py                  # 配置管理
├── cli.py                     # CLI入口
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

## 🧠 技术栈

- **语言**: Python 3.10+, asyncio
- **LLM**: OpenAI兼容API（MiniMax / GPT / Qwen等）
- **向量数据库**: ChromaDB（本地轻量）
- **Embedding**: sentence-transformers (BGE-small-zh-v1.5)
- **Web框架**: FastAPI + Uvicorn
- **CLI**: Rich
- **搜索**: DuckDuckGo Search
- **天气**: wttr.in（免费API）

## 🔧 设计亮点

### 1. 意图识别 + 编排调度的两层架构
IntentionAgent负责理解用户意图并生成调度计划，OrchestrationAgent按计划执行——实现了关注点分离。

### 2. 同优先级并行执行
Priority 1的Agent（事项收集、偏好、搜索等）通过`asyncio.gather`并行执行，显著降低延迟。

### 3. 熔断器模式
当LLM连续失败时自动熔断，避免雪崩效应；一段时间后半开试探恢复。

### 4. 渐进式记忆
- 短期记忆：10轮滑动窗口，提供即时上下文
- 长期记忆：JSON持久化，跨会话保留偏好和历史

### 5. RAG企业知识问答
基于ChromaDB + BGE的向量检索，严格基于知识库回答，避免幻觉。

## 📄 License

MIT
