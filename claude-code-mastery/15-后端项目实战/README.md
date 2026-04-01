# 第15节：后端项目实战

> 用 Claude Code 构建生产级别的 Node.js 后端 API

---

## 🎯 本节目标

- 用 Claude Code 构建完整的 REST API
- 掌握数据库设计和 ORM 使用
- 实现认证、授权、中间件

---

## 🏗️ 项目：记账应用后端 API

接续第14节的前端，我们来构建配套的后端。

---

## 第一步：项目初始化

```bash
mkdir budget-api
cd budget-api
claude

> 帮我创建一个记账应用的后端 API：

【技术栈】
- Node.js 22 + TypeScript
- Express.js
- Prisma ORM
- PostgreSQL（或 SQLite，本地开发）
- JWT 认证
- Zod 数据验证
- Jest 测试

【项目结构】
src/
├── controllers/      # HTTP 处理器
├── services/         # 业务逻辑
├── middlewares/      # 中间件
│   ├── auth.ts       # JWT 验证
│   ├── validate.ts   # 请求数据验证
│   └── errorHandler.ts
├── routes/           # 路由定义
├── types/            # TypeScript 类型
└── app.ts

prisma/
└── schema.prisma     # 数据库模型

请按以上结构初始化项目，安装所有依赖，配置 TypeScript
```

---

## 第二步：数据库设计

```bash
> 请设计记账应用的数据库 Schema（prisma/schema.prisma）：

【数据模型】

User（用户）：
- id: UUID 主键
- email: 唯一邮箱
- password: 加密密码
- name: 显示名称
- created_at, updated_at

Category（类别）：
- id: UUID
- name: 类别名（餐饮/交通/购物等）
- icon: 图标（emoji）
- color: 颜色（十六进制）
- user_id: 外键（每个用户可以自定义类别）
- is_default: 是否是系统默认类别

Transaction（交易记录）：
- id: UUID
- amount: 金额（Decimal，保留2位小数）
- type: INCOME 或 EXPENSE
- description: 描述
- date: 交易日期
- user_id: 外键
- category_id: 外键
- created_at, updated_at

【要求】
- 添加适当的索引（提高查询性能）
- 设置外键级联删除
- 生成初始数据迁移文件
```

---

## 第三步：认证 API

```bash
> 实现用户认证 API：

【接口】
POST /api/auth/register   # 注册
POST /api/auth/login      # 登录
POST /api/auth/logout     # 退出
GET  /api/auth/me         # 获取当前用户信息
POST /api/auth/refresh    # 刷新 Token

【要求】
- 密码用 bcrypt 哈希（不明文存储）
- 返回 JWT Access Token（15分钟过期）
- 用 httpOnly Cookie 存储 Refresh Token（7天过期）
- 登录失败不要透露"密码错误"还是"用户不存在"（安全考虑）
- 注册时发送验证邮件（可以先 mock，不真实发送）
- 所有请求都要验证数据格式（Zod）
```

---

## 第四步：业务 API

```bash
> 实现交易记录 CRUD API：

GET    /api/transactions         # 列表（支持分页、按月筛选、按类别筛选）
POST   /api/transactions         # 创建
GET    /api/transactions/:id     # 详情
PUT    /api/transactions/:id     # 修改
DELETE /api/transactions/:id     # 删除

GET    /api/stats/monthly        # 月度统计（各类别汇总）
GET    /api/stats/trend          # 月度趋势（近12个月）

【分页参数】：page, limit, month, year, category_id, type

【要求】
- 所有接口都需要 JWT 认证
- 用户只能访问自己的数据（权限检查）
- 金额统计要精确（用 Decimal，不用 Float）
- 列表接口返回总数和页码信息
```

---

## 第五步：中间件和错误处理

```bash
> 实现以下中间件：

1. 认证中间件（auth.ts）：
   - 验证 JWT token
   - 把用户信息注入到 req.user
   - 无效 token 返回 401

2. 请求验证中间件（validate.ts）：
   - 接受 Zod Schema 参数
   - 验证 body、query、params
   - 验证失败返回 400 + 详细错误信息

3. 全局错误处理（errorHandler.ts）：
   - 捕获所有未处理的错误
   - 区分：操作错误（预期的）vs 编程错误（BUG）
   - 生产环境不暴露错误堆栈
   - 所有错误都记录到日志

4. 请求日志中间件：
   - 记录：方法、路径、状态码、响应时间
   - 使用 morgan 或自定义实现
```

---

## 性能优化

```bash
> 帮我为 API 添加性能优化：

1. 数据库查询优化：
   - 检查 N+1 问题
   - 添加适当的 Prisma include/select
   - 确保重要查询都有索引

2. 响应缓存：
   - 用 node-cache 缓存统计数据（5分钟过期）
   - 当用户添加新交易时，自动清除缓存

3. 限流：
   - 用 express-rate-limit
   - 默认：100次/15分钟
   - 登录接口：5次/15分钟（防暴力破解）
```

---

## 📝 本节小结

1. 数据库设计：Prisma schema 定义模型，设置索引和关联
2. 认证：JWT + httpOnly Cookie，密码用 bcrypt 哈希
3. 权限控制：每个接口验证用户只能访问自己的数据
4. 错误处理：统一格式、区分错误类型、生产环境安全

---

## ✏️ 课后练习

1. 完成整个后端 API，确保能和第14节的前端对接
2. 用 Postman 或 curl 测试所有接口
3. 让 Claude 为 API 生成 Swagger 文档

---

## ➡️ 下一节

[第16节：全栈项目实战 →](../16-全栈项目实战/README.md)
