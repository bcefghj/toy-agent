# 第16节：全栈项目实战

> 把前后端联调起来，完成一个真正可以上线的全栈应用

---

## 🎯 本节目标

- 完成前后端联调
- 解决跨域、认证传递等常见问题
- 构建完整的全栈开发工作流

---

## 🔗 前后端联调步骤

### 第一步：解决跨域（CORS）

```bash
claude

> 帮我配置前后端的跨域设置：

后端（Express）：
- 安装 cors 包
- 允许前端开发地址 http://localhost:5173
- 允许携带 Cookie（credentials: true）
- 允许的 Headers：Content-Type、Authorization

前端（Vite）：
- 配置开发代理，把 /api 请求转发到 http://localhost:3000
- 这样前端就不需要写完整的后端地址了
```

### 第二步：统一 API 客户端

```bash
> 在前端项目中创建 src/lib/api.ts，封装所有 API 调用：

要求：
1. 基于 axios 创建实例，baseURL 从环境变量读取
2. 请求拦截器：自动添加 Authorization header
3. 响应拦截器：
   - 统一处理 401（自动跳转登录页）
   - 统一处理 500（显示全局错误提示）
4. 为每个 API 端点创建类型安全的函数：
   - auth.login(email, password)
   - transactions.list(params)
   - transactions.create(data)
   等等
```

### 第三步：状态管理联调

```bash
> 完善前端的 Zustand store，对接真实 API：

transactionStore.ts 需要：
1. 加载状态（isLoading）
2. 错误状态（error）
3. 分页（page, totalPages, hasMore）
4. 自动在适当时机清除缓存/重新加载
5. 乐观更新（先在 UI 显示，再等服务器确认）
```

---

## 🐛 常见联调问题与解决

### 问题1：Cookie 跨域不发送

```bash
> 我的登录 API 设置了 httpOnly Cookie，但前端发请求时 Cookie 没有被发送。
  请帮我排查并修复这个问题。
  
  当前配置：
  - 前端：axios，已设置 withCredentials: true
  - 后端：cors 配置了 credentials: true
  - 但 Cookie 还是不发送
  
  （通常原因是 sameSite 设置问题）
```

### 问题2：Token 过期处理

```bash
> 帮我实现 Token 自动刷新机制：

1. 当 API 返回 401 时，自动调用 /auth/refresh 获取新 Token
2. 刷新成功后，重新发送原来失败的请求
3. 刷新失败（refresh token 也过期），跳转到登录页
4. 同时有多个请求失败时，只发送一次刷新请求（不要并发刷新）
```

---

## 📊 完整数据流演示

```
用户点击"添加交易"
    ↓
前端表单验证（Zod）
    ↓
调用 transactions.create(data)
    ↓
axios 发送 POST /api/transactions（自动带 Token）
    ↓
后端验证 JWT
    ↓
后端 Zod 验证请求数据
    ↓
Service 层写入数据库（Prisma）
    ↓
清除统计缓存
    ↓
返回新建的 Transaction
    ↓
前端 Store 更新列表（乐观更新变为确认）
    ↓
UI 显示成功提示（toast notification）
```

---

## 🧪 全栈测试

```bash
> 帮我写端到端测试（E2E）：

使用 Playwright 框架，测试完整的用户流程：

1. 注册新用户
2. 登录
3. 添加一笔支出
4. 查看统计图表
5. 修改刚才的支出
6. 删除支出
7. 退出登录

每个步骤要有断言验证操作成功
```

---

## 🚀 部署准备

```bash
> 帮我准备生产部署配置：

前端：
- 运行 npm run build 检查有无构建错误
- 生成的静态文件在 dist/ 目录
- 配置 .env.production 文件

后端：
- 确认所有环境变量有 .env.example 示例
- 添加健康检查接口 GET /health
- 确认数据库迁移命令：npx prisma migrate deploy

Docker 化（可选）：
- 为前后端分别创建 Dockerfile
- 创建 docker-compose.yml 一键启动
```

---

## 📝 本节小结

1. 跨域问题：后端配置 CORS + 前端配置 Vite 代理
2. Token 管理：axios 拦截器自动处理 Token 附加和刷新
3. 状态管理：乐观更新提升用户体验
4. 测试：用 Playwright 做 E2E 测试保证质量

---

## ✏️ 课后练习

1. 完成完整的联调，让记账应用真正能跑起来
2. 添加一个功能：导出当月账单为 CSV 文件
3. 实现实时更新：用 WebSocket 当其他设备添加记录时自动更新

---

## ➡️ 下一节

[第17节：CI/CD 集成 →](../17-CI-CD集成/README.md)
