# L07 — MCP 集成：连接 Figma、数据库、外部工具

> **核心口号**：*"MCP 让 Codex 从'只能写代码'变成'能连接世界'。"*

---

## 什么是 MCP？

**MCP（Model Context Protocol）** 是 Anthropic 提出、现已成为行业标准的开放协议，让 AI 工具（Codex、Claude Code 等）能够连接外部服务和工具。

```
没有 MCP（以前）：
  Codex ←→ 你的代码库
  （只能操作本地文件和运行 Shell 命令）

有了 MCP：
  Codex ←→ 你的代码库
         ←→ Figma（读取设计稿）
         ←→ 数据库（查询真实数据）
         ←→ Sentry（分析线上错误）
         ←→ GitHub（管理 PR、Issue）
         ←→ Slack（发通知）
         ←→ 任何你想连的服务
```

---

## MCP 工作原理

```
┌─────────────────────────────────────────────────────┐
│                  MCP 架构                           │
│                                                     │
│  Codex CLI                                          │
│  ┌─────────────────────────────────────────────┐   │
│  │  MCP Client（内置在 Codex 里）              │   │
│  └──────────────┬──────────────────────────────┘   │
│                 │ MCP 协议通信                      │
│    ┌────────────┼────────────┐                      │
│    ▼            ▼            ▼                      │
│  MCP Server  MCP Server  MCP Server                 │
│  （Figma）   （数据库）   （GitHub）                │
│                                                     │
│  每个 MCP Server 提供一组"工具"给 Codex 调用       │
└─────────────────────────────────────────────────────┘
```

简单说：MCP Server 是个"插件"，把外部服务包装成 Codex 可以调用的工具。

---

## 配置 MCP

在 `~/.codex/config.json` 里配置 MCP：

```json
{
  "mcpServers": {
    "figma": {
      "command": "npx",
      "args": ["-y", "@figma/mcp-server"],
      "env": {
        "FIGMA_ACCESS_TOKEN": "你的 Figma Token"
      }
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@github/mcp-server"],
      "env": {
        "GITHUB_TOKEN": "你的 GitHub Token"
      }
    },
    "postgres": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres",
               "postgresql://localhost/mydb"]
    }
  }
}
```

---

## 常用 MCP 集成场景

### 场景一：Figma → 代码

```bash
# Codex 现在能读取 Figma 设计稿！
"读取 Figma 链接 https://www.figma.com/file/xxx 中的登录页面设计，
 用 React + TailwindCSS 实现它"

# Codex 会：
1. 连接 Figma MCP Server
2. 获取设计稿的颜色、尺寸、字体、间距
3. 生成对应的 React 组件
4. 颜色和尺寸精确对应设计稿
```

### 场景二：数据库查询

```bash
"查看 users 表的结构，然后帮我写一个查询
 过去 30 天内注册但没有完成首单的用户列表"

# Codex 会：
1. 通过 MCP 连接数据库
2. 查看 schema（表结构）
3. 基于真实表结构写出正确的 SQL
4. 你可以直接运行，不会有字段名错误
```

### 场景三：GitHub 管理

```bash
"帮我看一下 issue #123 的内容，然后基于这个 issue 
 写实现代码，最后创建一个 PR"

# Codex 会：
1. 读取 GitHub Issue 内容
2. 理解需求
3. 实现功能
4. 创建 PR，关联 Issue
```

### 场景四：Sentry 错误分析

```bash
"从 Sentry 拉取最近一周的 top 10 错误，
 找到最严重的那个，帮我修复"

# Codex 会：
1. 连接 Sentry MCP Server
2. 获取错误列表和堆栈信息
3. 在代码库中定位错误位置
4. 分析原因并修复
```

---

## 面试题

1. **MCP 是什么？它解决了什么问题？**
   > MCP（Model Context Protocol）是 AI 工具连接外部服务的开放标准协议。它解决了 AI 工具"信息孤岛"的问题——让 Codex 不只能操作本地代码，还能读取设计稿、查询数据库、管理 GitHub Issue 等。

2. **你在项目中用过哪些 MCP 集成？解决了什么问题？**
   > 参考答案：使用了 Figma MCP，让 Codex 直接读取设计稿生成组件代码，减少了设计与实现的偏差；使用了 GitHub MCP，让 Codex 根据 Issue 自动实现功能并创建 PR，提升了协作效率。

3. **MCP 和普通 API 调用有什么区别？**
   > 普通 API 需要你自己写代码来调用；MCP Server 把外部服务包装成标准工具，Codex 可以自主决定何时调用、如何组合这些工具，不需要你提前写好调用逻辑。

---

## 本课小结

```
✅ MCP = AI 工具连接外部服务的标准协议
✅ 配置在 ~/.codex/config.json 的 mcpServers 字段
✅ 常用集成：Figma、数据库、GitHub、Sentry
✅ Figma MCP：设计稿直接转代码
✅ 数据库 MCP：基于真实 Schema 写 SQL
✅ GitHub MCP：Issue → 代码 → PR 全流程自动化
```

---

➡️ 下一课：[L08 — 会话管理：保存、恢复、跨项目使用](./L08-session-management.md)
