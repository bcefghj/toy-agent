# 第09节：MCP 扩展工具

> 用 MCP 协议让 Claude Code 连接数据库、浏览器和任意外部工具

---

## 🎯 本节目标

- 理解 MCP（Model Context Protocol）是什么
- 安装和配置常用 MCP 服务器
- 用 MCP 扩展 Claude Code 的能力边界

---

## 🔌 什么是 MCP？

### 用电插座来理解

```
Claude Code 原本的能力：
┌─────────────────┐
│   Claude Code   │  能读写文件、运行命令
└─────────────────┘

加了 MCP 之后：
┌─────────────────┐
│   Claude Code   │──→ 数据库（查询、修改数据）
└────────┬────────┘──→ 浏览器（自动化网页操作）
         │          ──→ Slack（发消息）
         │          ──→ GitHub（读写 PR、Issues）
         └──────────→ 任何你想连接的服务

MCP 就是标准化的"插头"，让任何工具都能接入 Claude
```

### 技术定义（面试用）

> MCP（Model Context Protocol）是 Anthropic 制定的开放协议，定义了 AI 模型与外部工具之间的通信标准。通过 MCP，Claude Code 可以调用任何实现了 MCP Server 接口的外部服务，极大扩展了其能力边界。

---

## 📦 官方 MCP 服务器列表

| MCP 服务器 | 功能 | 适用场景 |
|-----------|------|---------|
| `@anthropic/mcp-server-filesystem` | 文件系统操作 | 复杂文件操作 |
| `@anthropic/mcp-server-github` | GitHub 操作 | PR、Issue 管理 |
| `@anthropic/mcp-server-postgres` | PostgreSQL 数据库 | 数据库查询 |
| `@anthropic/mcp-server-sqlite` | SQLite 数据库 | 轻量级数据库 |
| `@anthropic/mcp-server-puppeteer` | 浏览器自动化 | 网页截图、测试 |
| `@anthropic/mcp-server-slack` | Slack 消息 | 团队通知 |
| `@anthropic/mcp-server-memory` | 知识图谱记忆 | 持久化信息 |

---

## ⚙️ 安装和配置 MCP

### 方式1：通过 claude 命令添加

```bash
# 添加文件系统 MCP
claude mcp add filesystem npx @anthropic/mcp-server-filesystem /Users/yourname/projects

# 添加数据库 MCP（PostgreSQL）
claude mcp add postgres npx @anthropic/mcp-server-postgres postgresql://localhost/mydb

# 添加 GitHub MCP
claude mcp add github npx @anthropic/mcp-server-github

# 查看已添加的 MCP 服务器
claude mcp list

# 删除 MCP 服务器
claude mcp remove filesystem
```

### 方式2：编辑配置文件

配置文件位置：`~/.claude/settings.json` 或 `.claude/settings.json`

```json
{
  "mcpServers": {
    "postgres": {
      "command": "npx",
      "args": [
        "-y",
        "@anthropic/mcp-server-postgres",
        "postgresql://localhost/mydb"
      ]
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@anthropic/mcp-server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_xxxxxxxxxxxx"
      }
    },
    "puppeteer": {
      "command": "npx",
      "args": ["-y", "@anthropic/mcp-server-puppeteer"]
    }
  }
}
```

---

## 🗄️ 实战1：连接数据库

### 场景：分析你的数据库

```bash
# 先配置 PostgreSQL MCP
claude mcp add mydb npx @anthropic/mcp-server-postgres postgresql://localhost/blog

# 启动 Claude Code
claude

# 现在 Claude 可以直接查数据库了！
> 连接到数据库，告诉我：
  1. 有哪些表？
  2. users 表有哪些字段？
  3. 统计每个用户发布的文章数量，显示前10名

> 帮我写一个查询：找出最近30天注册但从未发过文章的用户

> 分析 posts 表，找出浏览量最高的5篇文章，并列出它们的标签
```

### 数据库 Schema 生成

```bash
> 读取数据库中的所有表结构，为我生成一个 Markdown 格式的数据库文档，
  包括每张表的字段名、类型、约束、说明
```

---

## 🌐 实战2：浏览器自动化

### 场景：自动测试网页

```bash
# 配置 Puppeteer MCP
claude mcp add browser npx @anthropic/mcp-server-puppeteer

claude

> 使用浏览器工具，访问 https://example.com：
  1. 截图保存为 screenshot.png
  2. 检查页面是否有 404 链接
  3. 找出页面上所有的表单元素
```

### 自动化数据采集

```bash
> 用浏览器工具访问 https://news.ycombinator.com，
  抓取首页前20条文章的：
  - 标题
  - 链接
  - 得分
  - 评论数
  
  保存为 hacker_news.json 文件
```

---

## 🐙 实战3：GitHub 集成

### 场景：AI 辅助代码审查

```bash
# 配置 GitHub MCP（需要 Personal Access Token）
claude mcp add github npx @anthropic/mcp-server-github

claude

> 帮我审查 GitHub 仓库 username/myproject 中的最新 PR：
  1. 读取 PR 的所有代码变更
  2. 检查是否有明显的 Bug
  3. 检查是否符合项目的代码规范
  4. 给出改进建议
  5. 如果没有问题，直接在 PR 上留言 "LGTM"

> 帮我创建一个 GitHub Issue：
  标题："[Bug] 用户登录后页面不刷新"
  内容包括：问题描述、复现步骤、期望行为、实际行为
  标签：bug, high-priority
```

---

## 🧠 实战4：记忆 MCP

### 场景：让 Claude 记住重要信息

```bash
# 配置 Memory MCP
claude mcp add memory npx @anthropic/mcp-server-memory

claude

> 记住以下关于这个项目的重要信息：
  - 生产数据库在 db.production.example.com
  - 部署时需要先通知运维团队（他们的 Slack 是 #ops）
  - 每周五不允许部署（防止周末出问题）
  - 测试环境的 URL 是 test.example.com

# 以后每次问到相关问题时，Claude 会自动想起这些信息
```

---

## 🛠️ 自定义 MCP 服务器

如果没有你需要的 MCP，可以自己写！

```javascript
// 一个简单的自定义 MCP 服务器示例
// my-mcp-server.js

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';

const server = new Server(
  { name: 'my-weather-tool', version: '1.0.0' },
  { capabilities: { tools: {} } }
);

// 注册一个工具
server.setRequestHandler('tools/list', async () => ({
  tools: [{
    name: 'get_weather',
    description: '获取指定城市的天气',
    inputSchema: {
      type: 'object',
      properties: {
        city: { type: 'string', description: '城市名称' }
      },
      required: ['city']
    }
  }]
}));

// 处理工具调用
server.setRequestHandler('tools/call', async (request) => {
  if (request.params.name === 'get_weather') {
    const city = request.params.arguments.city;
    // 这里调用真实的天气 API
    return {
      content: [{ type: 'text', text: `${city}今天晴，气温25°C` }]
    };
  }
});

// 启动服务器
const transport = new StdioServerTransport();
await server.connect(transport);
```

---

## 📝 本节小结

1. MCP = AI 与外部工具通信的标准协议，让 Claude 能连接任何服务
2. 常用 MCP：数据库、浏览器、GitHub、Slack
3. 配置方式：`claude mcp add` 命令 或 修改 `settings.json`
4. 高级用法：可以自己写 MCP Server 接入任何服务

---

## ✏️ 课后练习

1. 安装 SQLite MCP，创建一个测试数据库，让 Claude 查询数据
2. 安装 Puppeteer MCP，让 Claude 截图并分析一个网页的 UI
3. 思考：如果你的项目有一个内部 API，怎么写 MCP Server 让 Claude 访问它？

---

## ➡️ 下一节

[第10节：Hooks 自动化 →](../10-Hooks自动化/README.md)
