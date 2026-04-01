# Node.js + Express 项目 Rules 模板

将以下内容复制到你的项目根目录的 `.cursorrules` 文件中：

```markdown
# Node.js + Express 项目规范

## 技术栈
- Node.js 18+
- Express 4.x
- better-sqlite3 或 Prisma（数据库）
- JWT（认证）
- bcrypt（密码加密）
- dotenv（环境变量）

## 代码风格
- 使用 ES Modules（import/export），不用 CommonJS（require）
- 使用 async/await，不用 callback 和 .then
- 所有异步函数都要有 try-catch

## API 设计
- 遵循 RESTful 规范
- 统一返回格式：{ success: boolean, data: any, error?: string }
- HTTP 状态码要用对：200成功, 201创建, 400参数错误, 401未认证, 403无权限, 404未找到, 500服务器错误

## 安全规范
- 密码必须用 bcrypt 加密（不明文存储）
- 数据库查询用参数化（不拼接 SQL 字符串）
- JWT 要设置过期时间
- 敏感配置放 .env（不提交到 git）
- 错误信息不暴露内部细节给客户端

## 文件结构
- routes/：路由定义
- controllers/：业务逻辑
- middleware/：中间件
- models/：数据库模型
- utils/：工具函数

## 注释
- 每个路由处理函数写注释说明：接收什么参数，返回什么
- 复杂业务逻辑写中文注释

## 禁止事项
- 不在代码里硬编码 API key、密钥
- 不返回数据库错误的原始信息给客户端
- 不跳过输入验证
```
