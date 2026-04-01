# L06 — AGENTS.md：给 Codex 写"工作说明书"

> **核心口号**：*"AGENTS.md 是你写给 AI 的说明书——写得越好，AI 干活越省心。"*

---

## 什么是 AGENTS.md？

AGENTS.md 是放在项目根目录的一个 Markdown 文件，专门用来告诉 Codex（和其他 AI 工具）：
- 这个项目是做什么的
- 有哪些技术约定
- 哪些事情可以做、不能做
- 如何测试、如何提交代码

Codex 每次启动都会优先读取这个文件，相当于给 AI 做了"项目入职培训"。

---

## 完整的 AGENTS.md 模板

```markdown
# AGENTS.md — [项目名称] AI 工作指南

## 项目概述
[2-3 句话描述项目是什么、解决什么问题]

例如：这是一个企业内部的任务管理系统，后端使用 Python FastAPI，
前端使用 React + TypeScript，数据库使用 PostgreSQL + Redis。

## 目录结构
```
project/
├── backend/
│   ├── app/
│   │   ├── models/      # SQLAlchemy 数据库模型
│   │   ├── routers/     # FastAPI 路由处理器
│   │   ├── services/    # 业务逻辑层
│   │   └── utils/       # 工具函数
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/  # React 组件
│   │   ├── pages/       # 页面组件
│   │   └── hooks/       # 自定义 Hooks
│   └── tests/
└── docs/                # 项目文档
```

## 技术栈
- **后端**：Python 3.11, FastAPI, SQLAlchemy, Alembic
- **前端**：React 18, TypeScript, TailwindCSS, React Query
- **数据库**：PostgreSQL 15, Redis 7
- **测试**：pytest (后端), Jest + RTL (前端)
- **部署**：Docker, GitHub Actions CI/CD

## 编码规范

### Python（后端）
- 所有函数、方法必须有类型注解
- 使用 Black 格式化（`black --line-length 88`）
- 使用 isort 整理 imports
- 错误处理：使用 `app/utils/exceptions.py` 中的自定义异常
- 数据库操作：通过 Repository Pattern（`app/repositories/`）

### TypeScript（前端）
- 禁止使用 `any` 类型
- 组件使用函数式写法，不用 class components
- 状态管理：React Query（服务器状态）+ useState（本地状态）
- 样式：只用 TailwindCSS，禁止写内联样式

## 测试规范
- 新功能必须配套单元测试，覆盖率不低于 80%
- 测试文件命名：`test_[被测文件名].py`（后端）/ `[组件名].test.tsx`（前端）
- 运行测试：`pytest backend/tests/`（后端）/ `npm test`（前端）
- 测试通过后才能提交代码

## Git 规范
- Commit message 格式：`[类型]: [简短描述]`
  - 类型：feat, fix, refactor, test, docs, chore
  - 例：`feat: 添加用户邮件验证功能`
- 不要直接向 main 分支提交，走 PR 流程
- 每个 PR 只做一件事

## 禁止操作（重要！）
- 🚫 不要修改 .env 文件（只能改 .env.example）
- 🚫 不要删除数据库迁移文件（migrations/）
- 🚫 不要修改已发布的 API 接口的参数名（破坏兼容性）
- 🚫 不要使用 `import *`
- 🚫 不要在测试文件里写真实的 API 请求（用 Mock）
- 🚫 不要 `git push --force` 到 main/dev 分支

## 常用命令
```bash
# 后端开发
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
pytest tests/ -v

# 前端开发
cd frontend
npm install
npm run dev
npm test

# 数据库迁移
alembic upgrade head         # 应用迁移
alembic revision --autogenerate -m "描述"  # 生成迁移文件
```

## 相关文档
- API 文档：http://localhost:8000/docs（本地开发时）
- 数据库 Schema：docs/database-schema.md
- 部署文档：docs/deployment.md
```

---

## AGENTS.md 进阶技巧

### 技巧一：子目录 AGENTS.md

你可以在子目录里放 AGENTS.md，针对特定模块给指令：

```
project/
├── AGENTS.md              # 项目级别（全局指令）
├── backend/
│   └── AGENTS.md          # 后端专属指令
│       （"所有数据库查询使用 async session"）
└── frontend/
    └── AGENTS.md          # 前端专属指令
        （"组件必须有 Storybook story"）
```

### 技巧二：针对性的"避坑"说明

```markdown
## 已知坑点（避免 Codex 踩坑）

### 用户认证
- session 存储在 Redis 里，不在数据库，不要在 DB 里找 session 表
- JWT token 的 secret 在 settings.py 的 JWT_SECRET，不是 .env 的 SECRET_KEY

### 数据库
- User 表的 email 字段是加密存储的，不要直接做字符串比较
- 查询用户时总是加 `.filter(User.deleted_at.is_(None))`（软删除）

### 前端
- API 请求统一用 src/api/client.ts 里的 apiClient，不要用原生 fetch
```

### 技巧三：让 Codex 知道"怎么验证工作完成了"

```markdown
## 验收标准
当你完成一个功能时，请验证：
1. `pytest tests/ -v` 全部通过
2. `mypy app/ --ignore-missing-imports` 无类型错误
3. `black --check app/` 格式符合规范
4. 新功能在 Postman collection（docs/api.postman_collection.json）中有测试用例
```

---

## 面试题

1. **AGENTS.md 是什么？为什么它比直接在对话里说项目信息更好？**
   > AGENTS.md 是项目级别的 AI 指令文件，Codex 每次启动都会优先读取。比在对话里说更好是因为：持久化（不用每次重复说）、系统化（强制你整理项目约定）、团队共享（所有人用 Codex 都遵守同一规范）。

2. **如果你负责一个新项目，你会在 AGENTS.md 里写什么？**
   > 项目概述、目录结构、技术栈、编码规范（命名/格式化/错误处理）、测试规范、Git 规范、禁止操作、常用命令、已知坑点。

3. **AGENTS.md 和 README.md 有什么区别？**
   > README.md 是写给人看的项目说明（安装、使用、贡献指南）。AGENTS.md 是写给 AI 看的工作指南，更关注编码约定、禁止操作和 AI 行为规范，语言更精确、更命令式。

---

## 本课小结

```
✅ AGENTS.md = 给 AI 写的项目工作说明书
✅ 放在项目根目录，Codex 优先读取
✅ 关键内容：概述、结构、规范、禁止操作、常用命令
✅ 支持子目录级别的 AGENTS.md（模块级别指令）
✅ 写"坑点"说明，帮 Codex 避免常见错误
✅ 写"验收标准"，让 Codex 知道如何检验工作
```

---

➡️ 下一课：[L07 — MCP 集成：连接 Figma、数据库、外部工具](./L07-mcp-integration.md)
