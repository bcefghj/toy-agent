# L02 — 环境搭建：安装、配置、第一次运行

> **核心口号**：*"从零到第一行 AI 生成的代码，只需 5 分钟。"*

---

## 本课目标

读完本课，你能：
- 成功安装 Codex CLI
- 完成账户认证（两种方式都会）
- 运行第一个 Codex 任务
- 理解基础配置文件

---

## 前置要求

```
必须有：
  ✅ Node.js 18 或更高版本
  ✅ npm（跟 Node.js 一起装的）
  ✅ ChatGPT Plus / Pro / Team / Edu 账户（最推荐）
     或者 OpenAI API Key（需要付费充值）

可选但推荐：
  📦 Git（后面项目实战会用到）
  🐍 Python 3.8+（部分示例用 Python）
```

**检查 Node.js 版本**：
```bash
node --version
# 应该显示 v18.0.0 或更高
# 如果没有，去 https://nodejs.org 下载安装
```

---

## 第一步：安装 Codex CLI

```bash
# 方法一：用 npm 全局安装（推荐）
npm install -g @openai/codex

# 方法二：用 Homebrew（macOS 用户）
brew install --cask codex

# 安装完成后验证
codex --version
# 应该显示版本号，例如：1.x.x
```

**常见问题：`command not found`**
```bash
# npm 全局目录没有加入 PATH，运行这个修复：
export PATH="$PATH:$(npm prefix -g)/bin"

# 永久生效（加入你的 ~/.zshrc 或 ~/.bashrc）：
echo 'export PATH="$PATH:$(npm prefix -g)/bin"' >> ~/.zshrc
source ~/.zshrc
```

**国内网络问题（如果安装很慢）**：
```bash
# 使用淘宝镜像
npm install -g @openai/codex --registry=https://registry.npmmirror.com

# 如果运行时 502 错误，设置代理
export HTTPS_PROXY=http://127.0.0.1:7890
```

---

## 第二步：账户认证

Codex 支持两种认证方式：

### 方式 A：ChatGPT 账户登录（推荐）

```bash
codex login
# 会自动打开浏览器进行 OAuth 登录
# 登录你的 ChatGPT Plus/Pro 账户即可
```

**优点**：
- 包含在 Plus/Pro 订阅中，不额外收费
- 无需管理 API Key
- 模型更新自动同步

**需要**：ChatGPT Plus（$20/月）或更高级账户

---

### 方式 B：API Key 认证

```bash
# 设置环境变量
export OPENAI_API_KEY="sk-..."

# 或者创建配置文件
mkdir -p ~/.codex
cat > ~/.codex/config.json << 'EOF'
{
  "model": "codex-mini-latest",
  "apiKey": "sk-你的API-Key"
}
EOF
```

**注意**：API Key 方式需要单独付费（按 token 计费）

---

## 第三步：第一次运行

```bash
# 创建一个测试项目目录
mkdir my-first-codex-project
cd my-first-codex-project

# 启动 Codex！
codex
```

启动后你会看到一个终端界面，然后试着输入：

```
你（在 Codex 界面输入）：
> 写一个 Hello World 的 Python 脚本，然后运行它

Codex 会：
  1. 创建 hello.py 文件
  2. 写入代码：print("Hello, World!")
  3. 运行：python hello.py
  4. 给你看输出结果
```

---

## 第四步：理解三种运行模式

这是面试必考点！

```
┌─────────────────────────────────────────────────────┐
│              Codex 三大安全模式                     │
├─────────────────────────────────────────────────────┤
│                                                     │
│  🟡 suggest（建议模式）— 默认                      │
│     Codex 给出建议，每步都需要你确认               │
│     适合：新手学习、重要项目                       │
│     命令：codex                                    │
│                                                     │
│  🟠 auto-edit（自动编辑模式）                      │
│     可以自动修改文件，但运行命令需要确认           │
│     适合：日常开发、熟悉项目                       │
│     命令：codex --approval-mode auto-edit          │
│                                                     │
│  🔴 full-auto（全自动模式）                        │
│     完全自主运行，不需要你确认任何步骤             │
│     适合：CI/CD、可信任的自动化任务                │
│     命令：codex --approval-mode full-auto          │
│                                                     │
└─────────────────────────────────────────────────────┘
```

**新手建议**：从 `suggest` 模式开始，先观察 Codex 的每一步操作，理解它在做什么，再逐渐提高自动化程度。

---

## 第五步：基础配置文件

Codex 支持全局配置和项目级配置：

**全局配置**（`~/.codex/config.json`）：
```json
{
  "model": "codex-mini-latest",
  "approvalMode": "suggest",
  "notify": true,
  "history": {
    "maxSize": 1000,
    "saveHistory": true
  }
}
```

**项目配置**（在项目根目录创建 `AGENTS.md`）：
```markdown
# 项目 AI 指令

## 技术栈
- 语言：Python 3.11
- 框架：FastAPI
- 数据库：PostgreSQL

## 编码规范
- 所有函数必须有类型注解
- 使用 Black 格式化代码
- 测试文件放在 tests/ 目录

## 禁止操作
- 不要修改 .env 文件
- 不要删除数据库迁移文件
```

（AGENTS.md 的详细用法在 L06 课详细讲解）

---

## 常用命令速查

```bash
# 基础启动
codex                              # 交互式模式
codex "写一个排序函数"              # 直接传入任务

# 指定模型
codex --model codex-mini-latest    # 轻量快速
codex --model o4-mini              # 更强推理

# 安全模式
codex --approval-mode suggest      # 默认，每步确认
codex --approval-mode auto-edit    # 自动改文件
codex --approval-mode full-auto    # 完全自动

# 会话管理
codex --continue                   # 继续上次会话
/export session.json               # 在 Codex 内保存会话

# 图片输入（特别实用！）
codex -i error-screenshot.png "修复图中的错误"

# 其他
codex --help                       # 查看所有选项
codex --version                    # 查看版本
```

---

## 动手练习

完成以下练习，验证安装成功：

```
练习 1：基础验证
  在终端运行：codex "写一个计算斐波那契数列的 Python 函数"
  预期结果：Codex 创建一个 .py 文件并展示代码

练习 2：文件操作
  运行：codex "创建一个 README.md，描述一个假设的电商项目"
  预期结果：生成一个有内容的 README 文件

练习 3：运行命令
  在一个有 package.json 的项目中
  运行：codex "帮我查看当前项目的依赖版本"
  预期结果：Codex 运行 npm list 并解读结果
```

---

## 面试题

1. **Codex CLI 的安装要求是什么？为什么需要 Node.js？**
   > Codex CLI 基于 Node.js 开发，需要 Node.js 18+。通过 npm 全局安装后，`codex` 命令就在系统 PATH 中可用。

2. **Codex 的三种安全模式分别是什么？有什么区别？**
   > suggest（建议模式）每步需要用户确认；auto-edit 可以自动修改文件但运行命令需确认；full-auto 完全自主运行，适合 CI/CD 场景。

3. **为什么推荐用 ChatGPT 账户而不是 API Key？**
   > ChatGPT Plus/Pro 订阅包含 Codex 使用额度，不需要单独付费；同时无需管理 API Key 的安全风险，OAuth 登录更安全。

4. **AGENTS.md 是什么？有什么作用？**
   > 项目级别的 AI 指令文件，放在项目根目录，告诉 Codex 这个项目的技术栈、编码规范和禁止操作，让 AI 行为更符合项目要求。

---

## 本课小结

```
✅ npm install -g @openai/codex 完成安装
✅ codex login 完成认证
✅ 三种模式：suggest（默认）/ auto-edit / full-auto
✅ 全局配置：~/.codex/config.json
✅ 项目配置：AGENTS.md（放项目根目录）
✅ 可以用 -i 传入截图让 Codex 修复错误
```

---

➡️ 下一课：[L03 — 核心交互：自然语言→代码](./L03-basic-interaction.md)
