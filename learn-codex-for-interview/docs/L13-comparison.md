# L13 — 工具对比：Codex vs Claude Code vs Cursor

> **核心口号**：*"不同工具各有所长——知道选哪个，才是真正的高手。"*

---

## 三大 AI 编程工具全对比

```
┌──────────────────┬─────────────────┬─────────────────┬─────────────────┐
│  对比项          │  Codex CLI      │  Claude Code    │  Cursor         │
├──────────────────┼─────────────────┼─────────────────┼─────────────────┤
│  开发商          │  OpenAI         │  Anthropic      │  Cursor AI      │
│  运行方式        │  终端命令行     │  终端命令行     │  IDE 编辑器     │
│  AI 模型         │  GPT-4o/o4      │  Claude 3.7     │  可选多种模型   │
│  订阅方式        │  ChatGPT Plus+  │  独立计费       │  独立订阅       │
│  代码执行        │  ✅ 本地执行    │  ✅ 本地执行    │  ❌ 无（建议）  │
│  自主 Agent      │  ✅ 强          │  ✅ 更强        │  ⚠️  有限       │
│  MCP 支持        │  ✅             │  ✅             │  ✅             │
│  上下文窗口      │  200k           │  200k           │  取决于模型     │
│  沙箱安全        │  ✅ OS级沙箱    │  ✅ 沙箱        │  N/A            │
│  学习曲线        │  中等           │  中等           │  低（有UI）     │
│  开源            │  ✅ Apache 2.0  │  ✅ MIT         │  ❌ 闭源        │
└──────────────────┴─────────────────┴─────────────────┴─────────────────┘
```

---

## 各自的核心优势

### Codex CLI 的独特优势

```
✅ 绑定 ChatGPT 订阅（如果你已经订阅 Plus，基本免费用）
✅ GPT-5 系列模型（代码能力顶级）
✅ 企业级数据安全保证（OpenAI Enterprise 协议）
✅ 与 OpenAI 生态深度集成（ChatGPT、API）
✅ 响应速度快（首 token 约 1.2 秒）
✅ 目录管理精准（不乱放文件）
```

### Claude Code 的独特优势

```
✅ Agent 能力更强（复杂多步骤任务完成率更高）
✅ 代码理解深度更好（特别是复杂逻辑）
✅ 学习资料最丰富（开源社区活跃）
✅ 子 Agent 系统（把大任务拆分给多个 Agent）
✅ 并发任务（多个 worktree 同时工作）
```

### Cursor 的独特优势

```
✅ 最低学习曲线（图形界面，无需学命令行）
✅ 实时代码补全（打字时即时建议）
✅ IDE 深度集成（不用切换工具）
✅ Tab 补全体验最佳
✅ 适合不喜欢命令行的开发者
```

---

## 如何选择？

```
场景 → 推荐工具

已有 ChatGPT Plus 订阅
  → Codex CLI（免费附带，性价比最高）

需要自主完成复杂的多步骤任务
  → Claude Code（Agent 能力更强）

偏好 GUI，不喜欢命令行
  → Cursor

企业团队，安全要求高
  → Codex CLI（OpenAI Enterprise 保障）

想学习 AI Agent 原理
  → Claude Code（开源、社区学习资源最多）

同时使用多个工具（推荐）
  → Codex CLI（日常任务） + Claude Code（复杂项目）
```

---

## 面试题

1. **Codex CLI 和 Claude Code 最大的区别是什么？**
   > 两者都是本地运行的 AI 编程 Agent，架构相似。主要区别：Codex 使用 OpenAI 的 GPT 模型，绑定 ChatGPT 订阅，安全架构采用 OS 级沙箱；Claude Code 使用 Anthropic 的 Claude 模型，Agent 能力（特别是复杂多步骤任务）略强，开源社区生态更活跃。

2. **为什么你选择学 Codex 而不是 Cursor？**
   > Codex CLI 是真正的 AI Agent（能自主完成多步骤任务），而 Cursor 主要是代码补全和问答工具；我对 Agent 架构原理更感兴趣，Codex 让我能深入理解 Agent Loop、工具调用机制；另外，Codex 的终端工作流与 CI/CD 集成更自然。

3. **这些工具会取代程序员吗？**
   > 不会取代，但会转变角色。程序员从"写代码"转向"管理 AI 写代码"——设计架构、定义需求、review AI 产出、处理边界情况。会用 AI 工具的工程师会取代不会用的。这也是为什么现在学 Codex 很有价值。

---

## 本课小结

```
✅ Codex/Claude Code = AI Agent（自主执行），Cursor = AI 编辑器（辅助）
✅ Codex 优势：GPT模型+ChatGPT订阅绑定+企业安全
✅ Claude Code 优势：Agent能力强+开源社区活跃
✅ Cursor 优势：学习曲线低+IDE集成+实时补全
✅ 推荐：根据场景选择，或组合使用
✅ 面试答"为什么选这个"要有自己的理由
```

---

➡️ 下一课：[L14 — 实战项目一：用 Codex 构建 REST API](./L14-project-rest-api.md)
