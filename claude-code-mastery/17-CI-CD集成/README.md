# 第17节：CI/CD 集成

> 用 Claude Code 配置自动化测试和部署，让代码质量有保障

---

## 🎯 本节目标

- 用 GitHub Actions 实现 CI（持续集成）
- 配置自动部署到云平台
- 理解 DevOps 工作流

---

## 🔄 什么是 CI/CD？

```
开发者 push 代码
    ↓
CI（持续集成）自动触发：
    ├── 运行单元测试
    ├── 运行集成测试
    ├── 代码质量检查（Lint）
    ├── 安全扫描
    └── 构建检查
    
测试全部通过？
    ├── 否 → 通知开发者，阻止合并
    └── 是 → CD（持续部署）自动触发：
              ├── 构建 Docker 镜像
              ├── 推送到镜像仓库
              └── 部署到服务器
```

---

## ⚙️ 第一步：GitHub Actions 配置

```bash
claude

> 帮我为记账应用创建 GitHub Actions 工作流：

文件：.github/workflows/ci.yml

【触发条件】
- push 到 main 或 develop 分支
- 创建 Pull Request 到 main

【CI 流程】
1. 代码检出
2. 设置 Node.js 22
3. 安装依赖（缓存 node_modules）
4. 运行 TypeScript 类型检查
5. 运行 ESLint
6. 初始化测试数据库（SQLite）
7. 运行数据库迁移
8. 运行所有测试
9. 生成测试覆盖率报告
10. 构建检查（npm run build）

【要求】
- 使用矩阵策略，在 Node 20 和 22 上都运行测试
- 测试结果上传为 Artifact
- 失败时发送通知（GitHub 默认的邮件通知）
```

---

## 🚀 第二步：自动部署

```bash
> 创建部署工作流 .github/workflows/deploy.yml：

【触发条件】
只在 ci.yml 成功 AND push 到 main 分支时触发

【部署流程（部署到 Vercel/Railway）】

前端部署到 Vercel：
- 安装 Vercel CLI
- 使用 VERCEL_TOKEN（存在 GitHub Secrets）
- 执行 vercel --prod

后端部署到 Railway：
- 安装 Railway CLI
- 使用 RAILWAY_TOKEN（存在 GitHub Secrets）
- 执行数据库迁移：railway run npx prisma migrate deploy
- 部署服务

【部署后验证】
- 访问健康检查接口 /health
- 如果返回 200，部署成功
- 如果失败，自动回滚
```

---

## 🔒 第三步：安全配置

```bash
> 帮我配置 CI 安全扫描：

1. 依赖漏洞扫描：
   - 使用 npm audit
   - 发现高危漏洞时 CI 失败

2. 代码安全扫描：
   - 使用 GitHub 的 CodeQL
   - 扫描 SQL 注入、XSS 等漏洞

3. 密钥泄露检测：
   - 使用 git-secrets 或 truffleHog
   - 防止 API Key 意外提交
```

---

## 📊 完整 CI 配置文件

```yaml
# .github/workflows/ci.yml
name: CI Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    name: Test on Node ${{ matrix.node-version }}
    runs-on: ubuntu-latest
    
    strategy:
      matrix:
        node-version: [20, 22]
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node-version }}
          cache: 'npm'
      
      - name: Install dependencies
        run: npm ci
      
      - name: Type check
        run: npm run type-check
      
      - name: Lint
        run: npm run lint
      
      - name: Setup test database
        run: |
          cp .env.example .env.test
          npx prisma migrate deploy
        env:
          DATABASE_URL: "file:./test.db"
      
      - name: Run tests
        run: npm test -- --coverage
        env:
          DATABASE_URL: "file:./test.db"
          JWT_SECRET: "test-secret-key"
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

---

## 🔧 让 Claude Code 帮你排查 CI 错误

```bash
> 我的 GitHub Actions CI 失败了，错误信息是：

Error: Cannot find module '@/utils/helper'
    at Object.<anonymous> (/home/runner/work/budget-app/src/services/userService.ts:3:1)

请帮我分析原因并修复。
（提示：通常是路径别名配置问题，CI 环境和本地环境不同）
```

---

## 📝 本节小结

1. CI = 自动运行测试，保证代码质量
2. CD = 测试通过后自动部署
3. Secrets = 在 GitHub 设置中存储敏感配置，不要放在代码里
4. 矩阵测试 = 在多个版本的 Node.js 上测试

---

## ✏️ 课后练习

1. 为你的记账项目配置 CI/CD
2. 故意让一个测试失败，观察 CI 的反应
3. 配置部署到 Vercel（前端）或 Railway（后端），完成真正的自动部署

---

## ➡️ 下一节

[第18节：团队协作工作流 →](../18-团队协作工作流/README.md)
