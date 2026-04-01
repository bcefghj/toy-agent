# L08 — 会话管理：保存、恢复、跨项目使用

> **核心口号**：*"会话就是 Codex 的'记忆'——学会保存和恢复，让 Codex 记住你们做过的一切。"*

---

## 为什么需要会话管理？

```
没有会话管理时的痛点：
  第一天：你和 Codex 花了 2 小时讨论架构，
          确定了数据模型、API 设计...
  第二天：重新打开 Codex
          Codex：你好，我是 Codex，有什么可以帮你的？
          （完全不记得昨天的内容了！）

有了会话管理：
  /export session.json    （保存昨天的上下文）
  /load session.json      （今天接着用）
  Codex：好的，继续昨天的用户认证模块...
```

---

## 会话管理操作

### 保存会话

```bash
# 在 Codex 交互界面内输入
/export session.json
# 或者指定路径
/export ./sessions/feature-auth-2026-03-29.json
```

### 加载会话

```bash
# 在 Codex 交互界面内
/load session.json

# 启动时直接加载
codex --continue
# （加载最近一次的会话）
```

### 会话文件内容

```json
{
  "version": "1.0",
  "created_at": "2026-03-29T10:00:00Z",
  "project_path": "/Users/me/my-project",
  "messages": [
    {"role": "user", "content": "帮我设计用户认证系统"},
    {"role": "assistant", "content": "好的，我建议使用 JWT..."},
    ...
  ],
  "context": {
    "files_read": ["src/models/user.py", "src/routers/auth.py"],
    "commands_run": ["pytest tests/test_auth.py"]
  }
}
```

---

## 会话管理最佳实践

### 按功能保存会话

```
sessions/
├── feature-user-auth.json      # 用户认证功能开发
├── refactor-database.json      # 数据库重构
├── bugfix-payment-#123.json    # 支付模块 Bug 修复
└── setup-cicd.json             # CI/CD 配置
```

### 什么时候保存会话

```
✅ 完成一个阶段性工作时
✅ 解决了复杂问题、确定了架构方案时
✅ 准备下班前
✅ 切换到其他任务前

❌ 不需要保存的情况：
  - 简单的一次性任务
  - 探索性实验（不需要延续）
```

---

## 面试题

1. **为什么 Codex 需要会话管理？它的"记忆"是怎么实现的？**
   > 每次重启 Codex 就是一个全新的对话，没有之前的上下文。会话管理通过保存/恢复 messages 数组（对话历史）来实现"记忆"。本质上是把 LLM 的有状态交互持久化到磁盘。

2. **如何在团队中共享 Codex 会话？**
   > 将 session.json 文件提交到 Git 仓库（或者用共享存储），团队成员加载同一个会话文件，可以在同样的上下文下继续工作。

---

## 本课小结

```
✅ /export 保存会话，/load 恢复会话
✅ --continue 自动加载最近一次会话
✅ 按功能命名会话文件，便于管理
✅ 会话 = 对话历史 + 项目上下文
✅ 团队可以共享会话文件
```

---

➡️ 下一课：[L09 — CI/CD 集成：让 Codex 在流水线中自动跑](./L09-cicd.md)
