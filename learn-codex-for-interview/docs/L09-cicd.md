# L09 — CI/CD 集成：让 Codex 在流水线中自动跑

> **核心口号**：*"让 Codex 在你睡觉的时候跑测试、修 Bug、发 PR——这才是 AI 的真正价值。"*

---

## 为什么要把 Codex 集成到 CI/CD？

```
传统 CI/CD：
  代码提交 → 自动跑测试 → 测试失败 → 你手动修 Bug → 重新提交

集成 Codex 的 CI/CD：
  代码提交 → 自动跑测试 → 测试失败 → Codex 自动分析 → 
  Codex 自动修复 → Codex 创建 PR → 你 Review 并合并
```

这就是"AI 辅助开发"的终极形态：自动化的闭环。

---

## GitHub Actions 集成示例

### 基础配置：测试失败时自动修复

```yaml
# .github/workflows/codex-auto-fix.yml
name: Codex Auto Fix

on:
  push:
    branches: [main, develop]
  pull_request:

jobs:
  test-and-fix:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '18'
      
      - name: Install Codex CLI
        run: npm install -g @openai/codex
      
      - name: Run Tests
        id: tests
        run: pytest tests/ -v
        continue-on-error: true
      
      - name: Auto Fix with Codex (if tests fail)
        if: steps.tests.outcome == 'failure'
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
        run: |
          codex --approval-mode full-auto \
            "测试失败了，分析失败原因并修复代码，确保所有测试通过"
      
      - name: Run Tests Again
        if: steps.tests.outcome == 'failure'
        run: pytest tests/ -v
      
      - name: Create PR if Fixed
        if: steps.tests.outcome == 'failure'
        uses: peter-evans/create-pull-request@v5
        with:
          title: "fix: Codex 自动修复测试失败"
          body: "由 Codex CLI 自动检测并修复的问题"
          branch: "codex/auto-fix-${{ github.run_number }}"
```

### 进阶配置：代码 Review 机器人

```yaml
# .github/workflows/codex-review.yml
name: Codex Code Review

on:
  pull_request:
    types: [opened, synchronize]

jobs:
  code-review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      
      - name: Install Codex CLI
        run: npm install -g @openai/codex
      
      - name: Get Changed Files
        id: diff
        run: |
          git diff --name-only origin/main HEAD > changed_files.txt
          cat changed_files.txt
      
      - name: Codex Review
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
        run: |
          codex --approval-mode suggest \
            "Review 这个 PR 的代码变更（changed_files.txt 里的文件），
             检查：1) 是否有 Bug 2) 是否符合项目规范（见 AGENTS.md）
             3) 有无安全漏洞 4) 性能问题
             用中文输出一份详细的 Review 报告"
      
      - name: Post Review Comment
        uses: actions/github-script@v6
        with:
          script: |
            // 将 Codex 的 Review 结果作为 PR 评论
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: process.env.REVIEW_RESULT
            })
```

---

## 在 CI/CD 中使用 Codex 的关键配置

### 认证方式

```bash
# CI/CD 中必须用 API Key（无法做 OAuth 登录）
# 在 GitHub Secrets 中设置 OPENAI_API_KEY
# 在 workflow 中使用：
env:
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
```

### 必须用 full-auto 模式

```bash
# CI/CD 中没有人工交互，必须用 full-auto
codex --approval-mode full-auto "任务描述"

# 或者设置环境变量
export CODEX_APPROVAL_MODE=full-auto
```

### 非交互模式

```bash
# 直接传入任务（不进入交互界面）
codex "运行测试并修复所有失败的用例"
# Codex 完成后自动退出，返回 exit code
```

---

## 最佳实践和注意事项

```
✅ 安全第一：
  - API Key 存在 GitHub Secrets，不要硬编码
  - CI/CD 中 Codex 只能操作 checked out 的代码
  - 生产环境的 CI/CD 保留人工 Review 步骤

✅ 成本控制：
  - 只在测试失败时触发 Codex（不是每次 push）
  - 设置最大重试次数（避免无限循环）

✅ 可观测性：
  - 记录 Codex 的操作日志
  - Codex 修改的代码走正常 PR Review 流程
  - 设置告警（Codex 操作失败时通知）
```

---

## 面试题

1. **如何在 GitHub Actions 中集成 Codex？需要注意什么？**
   > 安装 `@openai/codex`，用 API Key（存 GitHub Secrets）认证，使用 `full-auto` 模式（无人值守），直接命令行传任务。注意：不要在生产流水线完全自动化，保留人工 Review；控制触发条件避免不必要的 API 消耗。

2. **Codex 在 CI/CD 中能做哪些事情？**
   > 测试失败时自动分析和修复；代码提交时自动做 Code Review；生成 release notes；检查代码规范；自动更新文档。

3. **用 Codex 做自动化 Code Review 有什么优缺点？**
   > 优点：24/7 不间断、检查一致、速度快、覆盖规范检查。缺点：无法理解业务上下文和团队隐性知识、可能有误报、不能替代人工 Review（特别是安全和架构层面）。

---

## 本课小结

```
✅ CI/CD 中必须用 API Key 认证（不能 OAuth）
✅ CI/CD 中必须用 full-auto 模式
✅ 核心场景：测试失败自动修复、PR 自动 Review
✅ 关键原则：保留人工 Review 步骤，不完全自动化
✅ 成本控制：有条件触发，设置最大重试次数
```

---

➡️ 下一课：[L10 — Agent 架构：工具循环是怎么运作的](./L10-agent-architecture.md)
