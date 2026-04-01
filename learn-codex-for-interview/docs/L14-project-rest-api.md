# L14 — 实战项目一：用 Codex 构建 REST API

> **核心口号**：*"从 0 到一个完整的 API，全程 AI 驱动——这就是你简历上的项目。"*

---

## 项目目标

用 Codex CLI 构建一个**任务管理 REST API**，包含：
- 用户注册 / 登录（JWT 认证）
- 任务的增删改查（CRUD）
- 单元测试
- API 文档

完成后，你可以把这个项目写进简历！

---

## 项目技术栈

```
后端框架：Python FastAPI
数据库：SQLite（开发用，轻量无需安装）
认证：JWT
测试：pytest
文档：自动生成（FastAPI 内置 Swagger）
```

---

## 第一步：初始化项目

```bash
# 创建项目目录
mkdir task-manager-api
cd task-manager-api

# 初始化 Git
git init

# 启动 Codex
codex
```

---

## 第二步：创建 AGENTS.md（先告诉 Codex 项目规则）

在 Codex 里输入：
```
帮我创建一个 AGENTS.md，说明这是一个 FastAPI 任务管理 API，
使用 Python 3.11，SQLite 数据库，JWT 认证，pytest 测试。
目录结构是 app/（代码）和 tests/（测试）。
要求：所有函数有类型注解，测试覆盖率 80%+。
```

---

## 第三步：项目初始化

```
初始化这个 Python 项目：
- 创建 requirements.txt（包含 fastapi, uvicorn, sqlalchemy, 
  python-jose, passlib, pytest, httpx）
- 创建基础目录结构：app/models/, app/routers/, app/services/
- 创建 app/main.py（FastAPI 入口）
- 创建 app/database.py（SQLite 数据库配置）
```

---

## 第四步：用户系统

```
创建用户注册和登录功能：

1. app/models/user.py - User 数据库模型（id, username, email, password_hash, created_at）
2. app/schemas/user.py - Pydantic 数据验证模型
3. app/services/auth.py - 认证逻辑（密码哈希、JWT 生成/验证）
4. app/routers/auth.py - 注册和登录 API 接口

接口设计：
- POST /auth/register（用户注册）
- POST /auth/login（返回 JWT token）
- GET /auth/me（获取当前用户信息，需要认证）
```

---

## 第五步：任务 CRUD

```
创建任务管理功能：

1. app/models/task.py - Task 数据库模型
   （id, title, description, status, priority, user_id, created_at, updated_at）
2. app/schemas/task.py - 数据验证模型
3. app/routers/tasks.py - 任务 CRUD 接口

接口设计：
- GET /tasks - 获取当前用户的所有任务（支持过滤：status, priority）
- POST /tasks - 创建任务
- GET /tasks/{task_id} - 获取单个任务
- PUT /tasks/{task_id} - 更新任务
- DELETE /tasks/{task_id} - 删除任务
```

---

## 第六步：写测试

```
为以下功能写完整的单元测试：
- 用户注册（成功、邮箱已存在、密码太短）
- 用户登录（成功、密码错误、用户不存在）
- 任务 CRUD（CRUD 各操作，包含边界情况）
- 权限验证（未登录访问、访问他人任务）

使用 pytest + httpx 的 TestClient
```

---

## 第七步：运行并验证

```bash
# 让 Codex 运行验证
"运行所有测试，确保通过。然后启动服务，访问 http://localhost:8000/docs 看看 API 文档是否正确"
```

---

## 项目最终结构

```
task-manager-api/
├── AGENTS.md
├── requirements.txt
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models/
│   │   ├── user.py
│   │   └── task.py
│   ├── schemas/
│   │   ├── user.py
│   │   └── task.py
│   ├── routers/
│   │   ├── auth.py
│   │   └── tasks.py
│   └── services/
│       └── auth.py
└── tests/
    ├── conftest.py
    ├── test_auth.py
    └── test_tasks.py
```

---

## 如何写进简历

```
项目名：Task Manager API — AI 驱动的任务管理后端系统

技术栈：Python, FastAPI, SQLAlchemy, JWT, pytest

项目描述：
  使用 OpenAI Codex CLI 构建了一个完整的 RESTful API 服务，
  包含用户认证系统和任务 CRUD 功能。全程使用 AI 辅助开发，
  通过 AGENTS.md 规范 AI 行为，实现了 85%+ 的测试覆盖率。

核心亮点：
  ✅ 完整的 JWT 认证流程（注册/登录/权限验证）
  ✅ RESTful API 设计（符合 REST 规范）
  ✅ 自动化测试（pytest，覆盖率 85%+）
  ✅ 自动 API 文档（FastAPI Swagger UI）
  ✅ AI 辅助开发（Codex CLI，开发效率提升约 3x）

GitHub：https://github.com/你的用户名/task-manager-api
```

---

## 面试问答准备

**Q：这个项目是你独立完成的还是 AI 写的？**
> "我用 Codex CLI 辅助开发——我设计了整体架构和 API 接口规范，编写了 AGENTS.md 告诉 AI 项目约定，然后通过自然语言指令驱动 Codex 生成代码。所有代码我都 Review 过，测试全部是我要求 Codex 编写并验证通过的。这就是 AI 时代的开发方式：工程师专注架构和决策，AI 处理实现细节。"

**Q：用 Codex 开发和自己手写代码有什么区别？**
> "开发速度快了约 3 倍，但需要我更清楚地表达需求。我学会了如何写清晰的需求描述，如何通过 AGENTS.md 约束 AI 行为，如何 Review AI 生成的代码找出问题。这些都是在 AI 时代非常有价值的能力。"

---

## 本课小结

```
✅ 完整项目：FastAPI + JWT + SQLite + pytest
✅ AGENTS.md 先行：规范 AI 行为是关键
✅ 分步骤驱动 Codex：初始化 → 用户系统 → 任务 CRUD → 测试
✅ 如何把项目写进简历（有具体模板可用）
✅ 面试回答"AI 写的项目"的正确方式
```

---

➡️ 下一课：[L15 — 实战项目二：用 Codex 做代码 Review 工具](./L15-project-code-review.md)
