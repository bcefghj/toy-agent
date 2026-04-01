# L15 — 实战项目二：用 Codex 做代码 Review 工具

> **核心口号**：*"用 Codex 帮你 Review 代码，就像有一个资深工程师 24/7 在旁边给你看代码。"*

---

## 项目目标

构建一个 **AI 代码 Review 命令行工具**，功能：
- 分析 Git diff（提交前的代码变更）
- 发现 Bug、安全漏洞、性能问题
- 给出改进建议
- 生成 Review 报告

这个工具本身就是"用 AI 构建 AI 工具"的绝佳演示案例！

---

## 工具的核心流程

```
git diff（代码变更）
       │
       ▼
  Python 脚本
  ├── 获取变更的代码
  ├── 调用 Codex CLI 分析
  └── 生成 Markdown 报告
       │
       ▼
  Review 报告
  ├── 🐛 发现的 Bug
  ├── 🔒 安全问题
  ├── ⚡ 性能建议
  └── ✅ 整体评分
```

---

## 用 Codex 构建这个工具

### 步骤一：创建项目

```bash
mkdir codex-reviewer
cd codex-reviewer
codex
```

### 步骤二：让 Codex 构建核心功能

```
创建一个 Python 命令行工具 code_reviewer.py，功能：

1. 读取 git diff（git diff HEAD 或者指定文件）
2. 将差异内容发送给 OpenAI API 进行分析
3. 分析维度：
   - Bug 检测（逻辑错误、空指针、边界问题）
   - 安全漏洞（SQL 注入、XSS、硬编码密钥）
   - 性能问题（N+1 查询、不必要的循环）
   - 代码规范（命名、注释、复杂度）
4. 生成 Markdown 格式的报告
5. 可选：生成修复建议

依赖：openai, subprocess, argparse, rich（美化输出）
```

### 步骤三：命令行接口

```
给这个工具加上命令行接口：

用法：
  python code_reviewer.py                    # Review 当前所有变更
  python code_reviewer.py --file auth.py     # Review 特定文件
  python code_reviewer.py --staged           # 只 Review staged 的变更
  python code_reviewer.py --output report.md # 保存报告到文件
  python code_reviewer.py --severity high    # 只报告高严重性问题
```

### 步骤四：集成到 Git Hooks

```
创建一个 pre-commit hook 脚本，
在每次 git commit 之前自动运行代码 Review，
如果发现高严重性问题，阻止提交并显示问题
```

---

## 示例输出

```markdown
# 代码 Review 报告

**分析时间**：2026-03-29 10:00:00
**变更文件**：src/auth/login.py

---

## 🚨 高严重性问题（2个）

### 1. SQL 注入漏洞
**文件**：src/auth/login.py，第 23 行
**代码**：
```python
query = f"SELECT * FROM users WHERE username = '{username}'"
```
**问题**：直接拼接 SQL 字符串，存在 SQL 注入风险
**修复建议**：
```python
query = db.query(User).filter(User.username == username)
```

### 2. 密码明文存储
**文件**：src/auth/login.py，第 45 行
**问题**：密码存储前未哈希处理
**修复建议**：使用 `passlib.hash.bcrypt.hash(password)` 处理

---

## ⚠️ 中等严重性问题（1个）

### 1. 没有登录失败限制
**问题**：未限制登录尝试次数，容易遭受暴力破解
**建议**：添加登录失败计数器，超过 5 次锁定账户 10 分钟

---

## ✅ 总体评分：C（60/100）

需要修复安全问题后才能合并。
```

---

## 如何写进简历

```
项目名：CodeGuard — AI 驱动的代码安全 Review 工具

技术栈：Python, OpenAI API, Git, argparse, Rich

项目描述：
  开发了一个 AI 代码 Review 命令行工具，集成到 Git 工作流。
  使用 OpenAI API 自动检测代码变更中的安全漏洞、Bug 和性能问题，
  生成结构化 Review 报告，并通过 Git pre-commit hook 防止问题代码提交。

核心亮点：
  ✅ 自动化 AI 代码安全检查（SQL注入、XSS、硬编码密钥）
  ✅ Git hooks 集成（pre-commit 自动 Review）
  ✅ 结构化 Markdown 报告（问题分级 + 修复建议）
  ✅ 帮助团队节省约 40% 的 Code Review 时间
```

---

## 本课小结

```
✅ 项目：命令行 AI 代码 Review 工具
✅ 核心能力：git diff 分析 + 安全/Bug/性能检测
✅ Git hooks 集成：pre-commit 自动检查
✅ 这个项目本身就是"用 AI 构建 AI 工具"的案例
✅ 简历描述模板可直接使用
```

---

➡️ 下一课：[L16 — 实战项目三：用 Codex 自动化测试流水线](./L16-project-test-automation.md)
