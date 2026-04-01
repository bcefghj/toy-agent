# 第 15 课：实战项目 3——全栈项目（前后端 + 数据库）

> **学习目标：** 用 Cursor 做一个有前端、后端、数据库的完整全栈应用，这是简历中最有说服力的项目

---

## 🎯 项目目标

**做什么：** 一个完整的笔记应用（类似印象笔记的简化版）

**为什么选这个项目：**
- 涵盖前后端所有关键概念
- 有真实的用户场景
- 面试时容易解释清楚
- 技术深度足够写进简历

**功能：**
- 用户注册/登录（JWT 认证）
- 创建/编辑/删除笔记
- 笔记分类（标签）
- 搜索笔记
- 数据存储在真实数据库

---

## 🛠️ 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| **前端** | React + Tailwind CSS | 现代 UI 框架 |
| **后端** | Node.js + Express | API 服务器 |
| **数据库** | SQLite | 轻量级，不用安装 |
| **认证** | JWT（JSON Web Token）| 用户登录认证 |
| **工具** | Nodemon、Axios | 开发工具 |

> 💡 选 SQLite 是因为不需要额外安装数据库软件，文件就是数据库，部署也简单

---

## 📁 项目结构

```
notes-app/
├── backend/                    ← 后端代码
│   ├── server.js              ← 入口文件
│   ├── routes/
│   │   ├── auth.js           ← 注册/登录路由
│   │   └── notes.js          ← 笔记 CRUD 路由
│   ├── middleware/
│   │   └── auth.js           ← JWT 验证中间件
│   ├── database/
│   │   └── init.js           ← 数据库初始化
│   └── package.json
│
├── frontend/                   ← 前端代码
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   └── Notes.jsx
│   │   ├── components/
│   │   │   ├── NoteCard.jsx
│   │   │   ├── NoteEditor.jsx
│   │   │   └── Navbar.jsx
│   │   └── api/
│   │       └── client.js     ← API 请求封装
│   └── package.json
│
└── README.md
```

---

## 🏗️ 开发流程

### Phase 1：后端搭建

用 Composer 生成后端：

```
帮我创建一个 Node.js + Express 的笔记应用后端：

数据库：SQLite（使用 better-sqlite3 包）
表结构：
- users 表：id, email, password_hash, created_at
- notes 表：id, user_id, title, content, tags, created_at, updated_at

API 路由：
- POST /api/auth/register（注册）
- POST /api/auth/login（登录，返回 JWT）
- GET /api/notes（获取当前用户的所有笔记）
- POST /api/notes（创建笔记）
- PUT /api/notes/:id（修改笔记）
- DELETE /api/notes/:id（删除笔记）
- GET /api/notes/search?q=关键词（搜索笔记）

认证：用 JWT，所有 /api/notes 路由需要验证 token
密码：用 bcrypt 加密

请创建所有必要的文件
```

### Phase 2：前端搭建

```
用 Vite + React + Tailwind CSS 创建前端：

页面：
1. 登录页（/login）：邮箱+密码表单，有"去注册"链接
2. 注册页（/register）：邮箱+密码+确认密码
3. 笔记主页（/notes，需要登录）：
   - 左侧：笔记列表（可搜索）
   - 右侧：笔记编辑器（标题+内容）
   - 顶部：应用名 + 用户信息 + 退出登录

状态管理：使用 useState + useContext（不用 Redux）
API 请求：使用 axios
路由：使用 React Router v6
未登录访问 /notes 自动重定向到 /login
```

### Phase 3：前后端连接

```
帮我在前端创建 API 请求的封装层（src/api/client.js）：
- 基础 URL：http://localhost:3000
- 自动附加 JWT token（从 localStorage 读取）
- 统一的错误处理（token 过期自动跳转登录）
- 封装所有后端接口：login, register, getNotes, createNote, updateNote, deleteNote, searchNotes
```

---

## 🔑 关键技术点详解

### 1. JWT 认证流程

```
用户登录
   ↓
后端验证密码
   ↓
生成 JWT token（包含 user_id，有效期 7 天）
   ↓
返回 token 给前端
   ↓
前端存到 localStorage
   ↓
之后每次请求，在 Header 里带上：
Authorization: Bearer <token>
   ↓
后端验证 token，从中取出 user_id
   ↓
按 user_id 查询该用户的数据
```

用 Cmd+L 让 AI 解释每一步：
```
@backend/middleware/auth.js 解释这个 JWT 验证中间件的工作流程
```

### 2. 密码安全

密码不能明文存储，必须加密：

```javascript
// 注册时
const hashedPassword = await bcrypt.hash(password, 10);

// 登录时验证
const isValid = await bcrypt.compare(inputPassword, hashedPassword);
```

### 3. 前端路由保护

```javascript
// ProtectedRoute 组件
const ProtectedRoute = ({ children }) => {
    const token = localStorage.getItem('token');
    if (!token) {
        return <Navigate to="/login" />;
    }
    return children;
};
```

---

## 🧪 测试你的 API

在开发后端时，用以下方式测试 API（不用前端）：

### 方法 1：用 curl（终端）

```bash
# 注册
curl -X POST http://localhost:3000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"123456"}'

# 登录
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"123456"}'
```

### 方法 2：用 VS Code 的 REST Client 插件

让 AI 帮你创建测试文件：
```
帮我创建 test.http 文件，包含所有 API 的测试请求
使用 VS Code REST Client 格式
```

---

## 🚀 部署方案

### 后端：Railway（免费）

1. 注册 [railway.app](https://railway.app)
2. 连接 GitHub 仓库
3. 自动检测 Node.js 项目并部署

### 前端：Vercel（免费）

1. 注册 [vercel.com](https://vercel.com)
2. 导入 GitHub 仓库
3. 自动构建并部署

---

## 📝 可以写进简历的描述

```
全栈笔记应用（Node.js + React + SQLite）
- 独立完成前后端开发，使用 Cursor AI 辅助，开发效率提升 3 倍
- 实现 JWT 用户认证、CRUD 操作、全文搜索等核心功能
- 前端使用 React + Tailwind CSS，后端使用 Express + SQLite
- 部署到 Railway（后端）和 Vercel（前端），支持用户实际访问
```

---

## 🏆 面试时如何介绍这个项目

**开场（30 秒）：**
> "我做了一个全栈笔记应用，技术栈是 React 前端 + Node.js 后端 + SQLite 数据库。整个开发过程我使用了 Cursor AI 辅助，大幅提升了开发效率。"

**技术亮点（1 分钟）：**
> "在技术上，我实现了 JWT 无状态认证，这样后端不需要维护 session，可以轻松扩展。密码用 bcrypt 加密，保证安全性。前端用了 React Context 管理全局状态..."

**遇到的挑战（1 分钟）：**
> "最大的挑战是前后端跨域问题，我通过配置 CORS 中间件解决了。另一个挑战是 JWT token 过期处理，我在 axios 拦截器里统一处理 401 错误..."

---

## ✅ 本课检查清单

- [ ] 后端 API 能正常响应（用 curl 测试）
- [ ] 前端能注册、登录、退出
- [ ] 笔记的增删改查功能正常
- [ ] 搜索功能工作
- [ ] 代码有完整注释
- [ ] README 有部署说明
- [ ] 已部署到网上（有真实访问地址）

---

## ➡️ 下一课

[第 16 课：最佳实践——专业开发者的 Cursor 使用方式](16-best-practices.md)
