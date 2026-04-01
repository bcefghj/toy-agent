# 第18节：团队协作工作流

> 在团队项目中规范使用 Claude Code，让 AI 工具成为团队生产力倍增器

---

## 🎯 本节目标

- 在团队中建立 Claude Code 使用规范
- 用 AI 辅助代码审查
- 设计适合团队的 CLAUDE.md 和 Hooks

---

## 👥 团队 Claude Code 使用规范

### 文档化约定

```bash
claude

> 帮我为团队制定 Claude Code 使用规范文档：

需要包含：
1. 哪些任务适合用 Claude Code（代码生成、测试、文档）
2. 哪些任务不适合（架构设计决策、安全审查最终确认）
3. Prompt 编写规范（怎么提问质量更高）
4. 代码审查流程（AI 生成的代码如何审查）
5. 敏感信息处理（不能告诉 Claude 的东西）
6. 出错时的处理流程

保存为 docs/claude-code-guidelines.md
```

---

## 🔧 团队共享的 CLAUDE.md

```markdown
# [公司名] 工程规范

## 关于这个文件
这是团队共享的 Claude Code 配置，所有工程师的 Claude 会遵守这些规范。
不要修改这个文件！如需修改，请创建 PR 讨论后合并。

## 技术栈（公司统一标准）
- 语言：TypeScript（严格模式）
- 前端：Next.js 14 + shadcn/ui
- 后端：Node.js + Fastify
- 数据库：PostgreSQL + Prisma
- 测试：Vitest + Playwright

## 代码规范（强制执行）
- 所有函数必须有 JSDoc 注释
- 禁止使用 any 类型
- 必须处理所有的 Promise rejection
- API 响应必须有 TypeScript 类型定义

## 安全规范（绝对不能违反）
- 禁止在代码中写死任何密钥
- 禁止读取 .env 文件内容并输出
- 禁止修改生产数据库配置文件

## 分支命名规范
- feature/功能描述
- fix/bug描述
- refactor/重构描述

## Commit 信息格式
feat: 新功能描述
fix: bug修复描述
refactor: 重构描述
test: 测试相关
docs: 文档更新
```

---

## 🔍 AI 辅助代码审查

```bash
> 帮我审查这个 Pull Request 的代码：

[粘贴 git diff 输出]

请检查：
1. 逻辑错误（有没有明显的 Bug）
2. 安全问题（用户输入验证、SQL 注入、XSS 等）
3. 性能问题（N+1 查询、不必要的同步操作等）
4. 代码规范（命名、注释、类型安全）
5. 测试覆盖（有没有遗漏的测试场景）

输出格式：
- 必须修复（Blocker）：...
- 建议修复（Major）：...
- 可以优化（Minor）：...
- 写得好的地方：...
```

---

## 📋 Git 工作流自动化

```bash
> 帮我创建一个 git-hook 脚本（.git/hooks/pre-commit）：

在每次 commit 之前自动：
1. 运行 TypeScript 类型检查
2. 运行 ESLint（只检查变更的文件）
3. 运行相关测试（只运行受变更影响的测试）
4. 检查 commit 信息格式是否符合规范

如果任何步骤失败，阻止 commit 并显示具体错误
```

---

## 🤖 自动化 PR 描述生成

```bash
> 根据以下 git diff，帮我生成一个标准格式的 PR 描述：

[粘贴 git diff]

PR 描述格式：
## 变更摘要
（1-2句话总结做了什么）

## 变更类型
- [ ] 新功能
- [ ] Bug 修复
- [ ] 重构
- [ ] 文档

## 变更详情
（分点说明具体改了什么）

## 测试方案
（如何验证这个 PR 的改动是正确的）

## 潜在风险
（这个改动可能带来什么风险）
```

---

## 📊 团队生产力指标

用 Claude Code 帮你统计团队效率：

```bash
> 分析这个仓库的 Git 历史，生成一份团队生产力报告：

分析以下指标（最近30天）：
1. 每位成员的 commit 数量和代码行数变化
2. PR 从创建到合并的平均时间
3. 最常修改的文件/模块（可能是技术债务）
4. 测试覆盖率趋势
5. Bug 修复的平均时间

用 Markdown 格式输出报告
```

---

## 📝 本节小结

1. 团队规范：用 CLAUDE.md 统一所有人的 Claude 行为
2. 代码审查：Claude 可以做初步审查，但最终判断要人工确认
3. Git 自动化：pre-commit hooks 保证代码质量门槛
4. PR 自动化：让 Claude 生成规范的 PR 描述

---

## ✏️ 课后练习

1. 为你的项目写一份 Claude Code 使用规范文档
2. 配置 pre-commit hook，在 commit 前自动运行 lint 和测试
3. 找一个开源 PR，让 Claude 对它进行代码审查，看看 Claude 能发现什么问题

---

## ➡️ 下一节

[第19节：面试全攻略 →](../19-面试准备/README.md)
