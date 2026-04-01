# AliGo 智能差旅助手

> 基于多智能体架构的 AI 旅行规划系统，参考阿里商旅 AliGo 方案设计

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green)
![MiniMax](https://img.shields.io/badge/LLM-MiniMax_M2.7-purple)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 宣传配图（小红书 / GitHub 展示）

仓库内已包含 **7 张 PNG**（封面、功能卡、饼图、柱状图、信息看板、架构图、界面示意），见 **[docs/images/](docs/images/)**。

- 配图说明：[docs/images/README.md](docs/images/README.md)
- 小红书文案与发图顺序：[docs/XIAOHONGSHU.md](docs/XIAOHONGSHU.md)
- 项目心路历程（完整复盘）：[docs/PROJECT_JOURNEY.md](docs/PROJECT_JOURNEY.md)

重新生成配图：

```bash
python3 -m pip install -r scripts/requirements-marketing.txt
python3 scripts/generate_marketing_assets.py
```

## 功能特性

- **多智能体协作** — 意图识别、行程规划、预算分析、智能问答四大智能体协同工作
- **快慢车道** — 规则引擎 + LLM 混合意图识别，兼顾速度和准确率
- **实时思考链** — 左侧面板实时展示各智能体的推理与协作过程
- **SSE 流式输出** — 响应实时流式返回，体验流畅
- **行程卡片** — 生成精美的逐日行程卡片，包含景点、餐饮、住宿推荐
- **预算图表** — 交互式饼图和柱状图展示费用构成，支持方案对比
- **对话式交互** — 像聊天一样规划旅行，支持多轮对话和行程修改

## 技术架构

```
用户 ──> FastAPI (SSE) ──> Orchestrator (编排器)
                              │
                    ┌─────────┼─────────┐
                    ▼         ▼         ▼
              IntentAgent  PlannerAgent  BudgetAgent
            (意图识别-快慢车道) (行程规划)    (预算分析)
                                          ▲
                              QAAgent ────┘
                           (旅行问答)
```

### 核心设计（参考 AliGo 方案）

| 特性 | 说明 |
|------|------|
| Handoffs + Routing 混合模式 | 行程规划走 Routing，信息查询走 Handoffs |
| 快慢车道意图识别 | 规则引擎快速路由 + LLM 深度分析 |
| 动态 Prompt 机制 | 根据对话阶段动态组装 Prompt |
| 上下文工程 | 会话级记忆管理，智能体间上下文共享 |
| 实时思考链 | Hook 机制捕获各阶段状态，SSE 推送 |

## 快速开始

### 1. 环境准备

```bash
# 要求 Python 3.10+
python --version
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入你的 MiniMax API Key
```

### 4. 启动服务

```bash
python run.py
```

### 5. 打开浏览器

访问 [http://localhost:8000](http://localhost:8000)

## 使用示例

### 旅行规划

```
用户：我想去三亚旅游，3天2晚，两个人，预算6000元

AliGo：
  [意图识别] → 行程规划
  [行程规划师] → 生成3天2晚详细行程
  [预算分析师] → 费用分析 + 图表
```

### 预算咨询

```
用户：去三亚旅游大概要花多少钱？

AliGo：
  [意图识别] → 预算咨询
  [预算分析师] → 三档方案对比 + 省钱建议
```

### 行程修改

```
用户：第二天不想去蜈支洲岛了，换成亚特兰蒂斯水世界

AliGo：
  [意图识别] → 修改行程
  [行程规划师] → 更新行程 + 重新计算预算
```

## 项目结构

```
bcefghj/
├── run.py                 # 启动入口
├── requirements.txt       # 依赖列表
├── .env.example           # 环境变量模板
├── app/
│   ├── main.py            # FastAPI 主应用
│   ├── config.py          # 全局配置
│   ├── llm.py             # MiniMax LLM 客户端
│   ├── schemas.py         # 数据模型
│   └── agents/
│       ├── base.py        # 智能体基类
│       ├── intent.py      # 意图识别（快慢车道）
│       ├── planner.py     # 行程规划智能体
│       ├── budget.py      # 预算分析智能体
│       ├── qa.py          # 问答智能体
│       └── orchestrator.py # 编排器（主规划智能体）
└── static/
    ├── index.html         # 主页面
    ├── css/style.css      # 样式
    └── js/app.js          # 前端交互
```

## 自定义 & 扩展

### 使用其他 LLM

修改 `.env` 中的配置即可适配任何 OpenAI 兼容 API：

```bash
MINIMAX_API_KEY=your-api-key
MINIMAX_MODEL=your-model-name
MINIMAX_BASE_URL=https://your-api-base-url/v1
```

支持的服务：MiniMax、OpenAI、DeepSeek、Qwen 等。

### 添加新的智能体

1. 在 `app/agents/` 下新建文件，继承 `BaseAgent`
2. 在 `orchestrator.py` 中注册并编写路由逻辑

## 参考资料

- [阿里商旅基于 AgentScope 构建多智能体差旅助手最佳实践](https://developer.aliyun.com/article/1713522)
- [AgentScope 开源框架](https://github.com/modelscope/agentscope)
- [MiniMax API 文档](https://platform.minimaxi.com/document)

## License

MIT
