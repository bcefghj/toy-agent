[English](./docs/en/README.md) | [中文](./README.md)

# 从零掌握 OpenAI Codex — 写进简历、赢得面试

> **The Agent is the Model. The Harness is your job.**
> AI 时代，代码不再由人类一行行敲出，但**会用 AI 写代码的人**才是未来最有价值的工程师。

---

```
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║      你 → 学会 Codex → 把项目写进简历 → 面试成功       ║
    ║                                                          ║
    ║   What is Codex CLI?                                     ║
    ║                                                          ║
    ║   User ──► "写一个 REST API"                            ║
    ║              │                                           ║
    ║              ▼                                           ║
    ║   Codex CLI (本地 AI Agent)                             ║
    ║   ├── 读懂你的整个项目                                  ║
    ║   ├── 自动写代码 / 改代码                               ║
    ║   ├── 运行 Shell 命令                                   ║
    ║   ├── 跑测试、修 Bug                                    ║
    ║   └── 连接外部工具 (MCP)                               ║
    ║              │                                           ║
    ║              ▼                                           ║
    ║   你的代码库（本地安全，只有上下文上传到 OpenAI）      ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
```

---

## 这个仓库是什么？

本仓库是一套**专为零基础学习者设计**的 OpenAI Codex 完整学习路径。

目标只有一个：**学完即可把 Codex 项目写进简历，并在面试中自信回答所有相关问题。**

- 零基础友好：不需要任何 AI 或编程背景
- 循序渐进：从"Codex 是什么"到"构建完整 AI Agent 项目"
- 面试导向：每章附有高频面试题和标准答案
- 动手优先：每章都有可运行的代码示例

---

## 为什么要学 Codex？

```
2025 年 8 月，OpenAI 内部实验：
  完全由 AI 生成代码的项目 ──► 5 个月内生成约 100 万行代码
  效率 = 人工编写的 1/10

工程师的角色正在转变：
  过去：写代码
  现在：设计环境 + 明确意图 + 构建反馈回路
  未来：你就是 AI 的"产品经理"
```

**会用 Codex 的人 = 带着 AI 团队工作的工程师**

在简历上写：*"使用 OpenAI Codex CLI 构建了 XX 项目，将开发效率提升 N 倍"*
这在 2026 年的求职市场上非常亮眼。

---

## 学习路线图

```
Phase 0：认知准备（第 1-2 课）
══════════════════════════════
L01  Codex 是什么？AI Agent 时代的新范式
L02  环境搭建：安装、配置、第一次运行

Phase 1：基础使用（第 3-5 课）
══════════════════════════════
L03  核心交互：自然语言 → 代码
L04  三大安全模式：你的代码有多安全？
L05  读懂整个项目：Codex 如何理解你的代码库

Phase 2：进阶技巧（第 6-9 课）
══════════════════════════════
L06  AGENTS.md：给 Codex 写"工作说明书"
L07  MCP 集成：连接 Figma、数据库、外部工具
L08  会话管理：保存、恢复、跨项目使用
L09  CI/CD 集成：让 Codex 在流水线中自动跑

Phase 3：深入原理（第 10-13 课）
══════════════════════════════
L10  Agent 架构：工具循环是怎么运作的
L11  上下文管理：200k token 如何用好
L12  沙箱安全：本地执行 + 云端推理的设计哲学
L13  与 Claude Code 对比：选哪个？为什么？

Phase 4：项目实战（第 14-17 课）
══════════════════════════════
L14  实战项目一：用 Codex 构建 REST API
L15  实战项目二：用 Codex 做代码 Review 工具
L16  实战项目三：用 Codex 自动化测试流水线
L17  项目包装：如何写进简历 + GitHub 展示

Phase 5：面试冲刺（第 18-20 课）
══════════════════════════════
L18  面试题全集：所有可能被问到的问题
L19  深度追问演练：技术细节如何回答
L20  现场 Demo 准备：让面试官眼前一亮
```

---

## 快速开始

```bash
# 第一步：安装 Codex CLI
npm install -g @openai/codex

# 第二步：登录（需要 ChatGPT Plus/Pro 账户）
codex login

# 第三步：在你的项目目录运行
cd your-project
codex

# 第四步：说话就行！
# "帮我写一个用户认证的 REST API"
# "找出这段代码里的 Bug"
# "帮我写单元测试"
```

---

## 课程目录

| 阶段 | 课时 | 标题 | 核心要点 |
|------|------|------|---------|
| Phase 0 | [L01](./docs/L01-what-is-codex.md) | Codex 是什么 | AI Agent 范式转变 |
| Phase 0 | [L02](./docs/L02-setup.md) | 环境搭建 | 安装、配置、第一次运行 |
| Phase 1 | [L03](./docs/L03-basic-interaction.md) | 核心交互 | 自然语言→代码 |
| Phase 1 | [L04](./docs/L04-security-modes.md) | 安全模式 | suggest/auto-edit/full-auto |
| Phase 1 | [L05](./docs/L05-codebase-understanding.md) | 理解代码库 | 上下文读取机制 |
| Phase 2 | [L06](./docs/L06-agents-md.md) | AGENTS.md | 项目级别的 AI 指令 |
| Phase 2 | [L07](./docs/L07-mcp-integration.md) | MCP 集成 | 连接外部工具 |
| Phase 2 | [L08](./docs/L08-session-management.md) | 会话管理 | 保存与恢复 |
| Phase 2 | [L09](./docs/L09-cicd.md) | CI/CD 集成 | 自动化流水线 |
| Phase 3 | [L10](./docs/L10-agent-architecture.md) | Agent 架构 | 工具循环原理 |
| Phase 3 | [L11](./docs/L11-context-management.md) | 上下文管理 | 200k token 策略 |
| Phase 3 | [L12](./docs/L12-sandbox-security.md) | 沙箱安全 | 本地+云端混合架构 |
| Phase 3 | [L13](./docs/L13-comparison.md) | 工具对比 | Codex vs Claude Code |
| Phase 4 | [L14](./docs/L14-project-rest-api.md) | 实战项目一 | REST API |
| Phase 4 | [L15](./docs/L15-project-code-review.md) | 实战项目二 | 代码 Review 工具 |
| Phase 4 | [L16](./docs/L16-project-test-automation.md) | 实战项目三 | 测试自动化 |
| Phase 4 | [L17](./docs/L17-resume-github.md) | 简历与展示 | 怎么写进简历 |
| Phase 5 | [L18](./docs/L18-interview-questions.md) | 面试题全集 | 100+ 高频问题 |
| Phase 5 | [L19](./docs/L19-deep-dive-answers.md) | 深度追问演练 | 技术细节回答 |
| Phase 5 | [L20](./docs/L20-demo-preparation.md) | Demo 准备 | 现场演示方案 |

---

## 面试一句话简介（先记住这句话）

> *"我使用 OpenAI Codex CLI 构建了一个 AI 辅助开发工具链，通过自然语言指令实现了代码生成、自动化测试和 CI/CD 集成，将团队迭代效率提升了约 60%。项目核心是理解 Codex 的 Agent 循环机制和沙箱安全模型，并通过 AGENTS.md 为项目定制了 AI 行为规范。"*

---

## 学完你能做什么？

```
✅ 用自然语言驱动 Codex 完成真实项目开发
✅ 理解 AI Agent 的工作原理（面试必考）
✅ 配置企业级 Codex 工作流（差异化竞争力）
✅ 在简历上写出有说服力的 AI 工程经验
✅ 自信回答面试官关于 Codex 的所有追问
✅ 构建个人 AI 辅助开发品牌
```

---

## License

MIT — 自由使用、分享、改编。

---

**The model is the agent. The harness is your job. Build great harnesses.**

**用好 Codex，AI 就是你的团队。**
