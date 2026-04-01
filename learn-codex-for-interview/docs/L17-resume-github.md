# L17 — 简历与展示：怎么把项目写进简历

> **核心口号**：*"项目做完只是开始，会包装才能脱颖而出。"*

---

## 简历上的 Codex 项目怎么写？

### 简历项目描述模板

```
项目名称：[项目名] — [一句话描述]

技术栈：[用到的技术，包括 Codex CLI]

项目描述：
  [2-3句话，说清楚：做了什么 + 用了什么技术 + 解决了什么问题]

核心成果（用数字说话）：
  ✅ [量化成果1，比如"开发效率提升 60%"]
  ✅ [量化成果2，比如"测试覆盖率 85%"]
  ✅ [核心技术亮点]

GitHub：[链接]
```

### 实际示例

```
项目名称：Task Manager API — AI 辅助构建的任务管理后端

技术栈：Python, FastAPI, SQLAlchemy, JWT, pytest, OpenAI Codex CLI

项目描述：
  使用 OpenAI Codex CLI 辅助开发的 RESTful API 服务，实现了用户认证
  和任务管理全流程。通过编写 AGENTS.md 规范 AI 行为，全程使用 AI 辅
  助开发，与传统开发相比效率提升约 3 倍。

核心成果：
  ✅ 完整 JWT 认证流程（注册/登录/权限验证）
  ✅ 测试覆盖率 87%（pytest + httpx）
  ✅ 自动 API 文档（FastAPI Swagger）
  ✅ 开发效率：2 天完成通常需要 1 周的工作量
  ✅ 深度理解 AI Agent 工作原理（Tool Use + Agent Loop）

GitHub：https://github.com/你的名字/task-manager-api
```

---

## GitHub 展示：让你的项目更专业

### 1. 完善 README.md

```markdown
# Task Manager API

> 使用 OpenAI Codex CLI 辅助开发的任务管理 REST API

## 亮点
- 🤖 AI 辅助开发（Codex CLI）：效率提升 3x
- 🔐 JWT 认证
- ✅ 87% 测试覆盖率
- 📖 自动 API 文档

## 快速开始
\`\`\`bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# 访问 http://localhost:8000/docs
\`\`\`

## AI 开发过程
[截图：Codex CLI 运行界面]
[截图：AI 生成代码的过程]

## 项目架构
[架构图]

## 测试覆盖率
[Coverage 报告截图]
```

### 2. 加上 Badges（徽章）

```markdown
![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-latest-green)
![Coverage](https://img.shields.io/badge/Coverage-87%25-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Codex](https://img.shields.io/badge/AI-OpenAI%20Codex-orange)
```

### 3. 录制演示视频（加分项）

```
录一段 2-3 分钟的演示视频：
1. 展示 Codex CLI 界面（你在输入指令）
2. Codex 生成代码的过程
3. 运行测试通过
4. API 文档展示

上传到 GitHub README 或者 YouTube，链接放在 README 里
```

---

## GitHub Profile 优化

```markdown
# 在你的 GitHub Profile README 里提到 AI 工具使用经验

## 🔧 技术栈
...
**AI 开发工具**：OpenAI Codex CLI, Claude Code, Cursor

## 🚀 近期项目
- [Task Manager API](链接) — AI 辅助构建的 REST API
- [CodeGuard](链接) — AI 代码安全 Review 工具
- [AutoTest](链接) — AI 测试自动化系统
```

---

## 面试自我介绍模板

```
"我最近在深入研究 AI 辅助开发，学习并实践了 OpenAI Codex CLI。

我做了三个相关项目：
第一个是用 Codex 从零构建了一个 FastAPI 任务管理 API，
包含 JWT 认证和 87% 的测试覆盖率；

第二个是一个 AI 代码 Review 工具，能自动检测安全漏洞和 Bug；

第三个是 AI 测试自动化系统，可以自动生成测试用例和修复失败测试。

通过这些项目，我深入理解了 AI Agent 的工作原理——
包括 Agent Loop、工具调用机制、上下文管理和沙箱安全模型。

我认为 AI 辅助开发是工程师的未来核心能力，
学会管理 AI 写代码和自己写代码一样重要。"
```

---

## 本课小结

```
✅ 简历项目描述：项目名 + 技术栈 + 描述 + 量化成果
✅ 量化很重要："效率提升3倍""覆盖率87%"比"提升很多"有说服力
✅ GitHub：完善 README + Badges + 演示视频
✅ 准备一段面试自我介绍（有模板可用）
✅ GitHub Profile 要体现 AI 工具使用经验
```

---

➡️ 下一课：[L18 — 面试题全集：所有可能被问到的问题](./L18-interview-questions.md)
