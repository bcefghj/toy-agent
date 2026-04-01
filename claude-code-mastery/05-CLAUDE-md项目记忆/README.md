# 第05节：CLAUDE.md 项目记忆

> 解决"Claude 每次都忘记我们讨论过什么"的问题

---

## 🎯 本节目标

- 理解 CLAUDE.md 的作用
- 会写高质量的 CLAUDE.md
- 理解全局/项目/目录三层配置

---

## 🧠 为什么需要 CLAUDE.md？

### 没有 CLAUDE.md 的痛点

```
第一次对话：
你："我们项目用 TypeScript，数据库用 PostgreSQL，ORM 用 Prisma"
Claude："好的！"
Claude 按要求写了代码...

第二次对话（新会话）：
你："帮我写一个用户查询接口"
Claude 写了...用 JavaScript 写的，没用 Prisma...

你："不对啊，我们用 TypeScript 和 Prisma 的！"
Claude："抱歉，我不知道你的技术栈..."
```

**每次新会话，Claude 都不记得你的项目！**

### 有了 CLAUDE.md 的效果

```
CLAUDE.md 就像给 Claude 的"入职培训文档"

每次会话开始，Claude 会自动读取这个文件，
了解你的项目背景，然后一开始就按你的规范工作。
```

---

## 📍 三层配置体系

Claude Code 按以下顺序读取 CLAUDE.md（后面的会覆盖前面的同名设置）：

```
优先级（从低到高）：

1️⃣ ~/.claude/CLAUDE.md          → 全局配置（所有项目都适用）
        ↓（被覆盖/补充）
2️⃣ ./CLAUDE.md                   → 项目根目录配置
        ↓（被覆盖/补充）
3️⃣ ./src/CLAUDE.md               → 子目录配置（monorepo 用）
```

**实际使用建议**：
- 全局文件：放你的个人偏好（比如"总是用中文回答我"）
- 项目文件：放项目特定的技术栈和规范（最重要）
- 子目录：大型项目不同模块有不同规范时才用

---

## 🚀 快速生成 CLAUDE.md

进入你的项目目录，运行：

```bash
cd your-project
claude
/init
```

Claude 会自动分析你的项目，生成一个 CLAUDE.md 文件。然后你再根据实际情况修改它。

---

## 📝 CLAUDE.md 标准模板

以下是一个专业项目的 CLAUDE.md 示例：

```markdown
# 项目：用户管理系统

## 项目概述
这是一个用 Node.js + React 构建的全栈用户管理系统。
后端提供 REST API，前端是单页应用。
目前处于开发阶段，还没有上线。

## 技术栈

### 后端
- **语言**：TypeScript（Node.js 22）
- **框架**：Express.js
- **数据库**：PostgreSQL 15
- **ORM**：Prisma
- **认证**：JWT
- **测试**：Jest + Supertest

### 前端
- **框架**：React 18
- **状态管理**：Zustand
- **UI 组件**：shadcn/ui
- **HTTP 客户端**：Axios
- **测试**：Vitest + React Testing Library

## 常用命令

```bash
# 开发
npm run dev          # 启动前端开发服务器（端口 3000）
npm run server       # 启动后端服务器（端口 8080）
npm run dev:all      # 同时启动前后端

# 数据库
npx prisma migrate dev   # 运行数据库迁移
npx prisma studio        # 打开数据库管理界面

# 测试
npm test             # 运行所有测试
npm run test:watch   # 监听模式运行测试

# 构建
npm run build        # 构建生产版本
```

## 项目目录结构

```
├── backend/
│   ├── src/
│   │   ├── routes/      # API 路由
│   │   ├── services/    # 业务逻辑
│   │   ├── models/      # Prisma 数据模型
│   │   └── middlewares/ # 中间件（认证、错误处理等）
│   └── prisma/
│       └── schema.prisma
└── frontend/
    └── src/
        ├── components/  # React 组件
        ├── pages/       # 页面组件
        ├── hooks/       # 自定义 Hooks
        └── stores/      # Zustand 状态
```

## 编码规范

### 命名
- 变量和函数：camelCase（如 `getUserById`）
- 组件：PascalCase（如 `UserCard`）
- 常量：UPPER_SNAKE_CASE（如 `MAX_RETRY_COUNT`）
- 文件：kebab-case（如 `user-service.ts`）

### 代码风格
- 使用 TypeScript 严格模式（`strict: true`）
- 函数优先用 `async/await`，不用 Promise 链
- 错误处理：所有 async 函数都要有 try/catch
- 注释：复杂逻辑加中文注释，简单代码不加

### 禁止事项
- 禁止使用 `any` 类型（必须用具体类型或 `unknown`）
- 禁止直接修改 state（必须通过 Zustand actions）
- 禁止在前端存储 JWT token 到 localStorage（用 httpOnly Cookie）

## API 规范

- 所有 API 路径以 `/api/v1` 开头
- 返回格式统一：`{ success: boolean, data: any, message: string }`
- 错误码：使用标准 HTTP 状态码（200/201/400/401/403/404/500）

## 数据库规范

- 表名：复数形式、snake_case（如 `user_profiles`）
- 主键：统一用 `id`，类型 `uuid`
- 时间字段：统一用 `created_at` 和 `updated_at`

## 测试规范

- 每个 service 函数都要有对应的单元测试
- API 接口都要有集成测试
- 测试覆盖率要求：>80%
```

---

## 🎯 全局 CLAUDE.md 示例

```bash
# 编辑全局配置
nano ~/.claude/CLAUDE.md
```

```markdown
# 全局 AI 偏好设置

## 语言
- 始终用中文回复我
- 代码注释也用中文

## 我的技术偏好
- JavaScript/TypeScript 优先
- 倾向于函数式编程风格
- 喜欢简洁的代码，不要过度封装

## 回答风格
- 给出解决方案前，先简单说明为什么这样做
- 如果有多种方案，列出优缺点让我选择
- 代码示例要有注释

## 我不喜欢的
- 不要在代码里加 "// TODO: 实现这里" 这种占位注释
- 不要生成超过需要的代码
```

---

## 💡 写好 CLAUDE.md 的关键原则

### ✅ 应该包含的内容

1. **项目概述**（1-2段）— Claude 能快速理解项目是什么
2. **技术栈明细**（具体版本）— 让 Claude 写出正确的代码
3. **常用命令**— 让 Claude 能直接运行正确的命令
4. **目录结构**— 让 Claude 知道文件放在哪里
5. **编码规范**— 让 Claude 的代码风格和你的一致
6. **明确的禁止项**— 避免 Claude 犯特定错误

### ❌ 不需要包含的内容

- Claude 通过读代码就能知道的内容
- 过于详细的 API 文档（太长 Claude 会忽略）
- 频繁变动的信息（放到代码注释里）
- 常识性的编程规范（DRY、SOLID 等，Claude 都知道）

---

## 🔄 维护 CLAUDE.md

### 什么时候更新？

- 添加了新的技术栈
- 改变了代码规范
- 有新的禁止事项
- 目录结构变化

### 更新的好时机

```
你："我们决定把 ORM 从 Prisma 换成 Drizzle，帮我更新 CLAUDE.md"

Claude 会：
→ 更新技术栈部分
→ 可能调整相关的命令
→ 调整编码规范中 ORM 相关的部分
```

---

## 📝 本节小结

1. CLAUDE.md = 给 Claude 的入职培训文档，每次会话自动读取
2. 三层配置：全局 → 项目 → 子目录，优先级依次升高
3. 用 `/init` 快速生成初始 CLAUDE.md
4. 关键内容：技术栈、命令、目录结构、编码规范、禁止项

---

## ✏️ 课后练习

1. 为你的第一个 Todo 项目创建一个 CLAUDE.md（用 `/init` 生成后修改）
2. 新开一个会话，让 Claude 给项目添加新功能，观察它是否遵循了 CLAUDE.md 里的规范
3. 创建一个全局 CLAUDE.md，设置你希望 Claude 总是用中文回答你

---

## ➡️ 下一节

[第06节：权限管理与安全 →](../06-权限与安全/README.md)
