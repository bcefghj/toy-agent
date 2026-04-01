# 第02节：环境安装与配置

> 手把手教你从零完成所有安装，遇到报错怎么解决都写在这里了

---

## 🎯 本节目标

- 安装 Node.js（Claude Code 的运行基础）
- 安装 Claude Code
- 完成 API 认证
- 验证安装成功

---

## 📋 安装前检查

打开终端，输入以下命令检查系统环境：

```bash
# 检查操作系统
uname -a          # Mac/Linux
winver            # Windows

# 检查是否已安装 Node.js
node --version

# 检查是否已安装 npm
npm --version
```

---

## 第一步：安装 Node.js

Claude Code 需要 **Node.js 版本 22 或更高**。

### Mac 安装方法（推荐用 Homebrew）

```bash
# 1. 安装 Homebrew（如果没有）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. 安装 Node.js
brew install node

# 3. 验证
node --version   # 应该显示 v22.x.x 或更高
npm --version    # 应该显示 10.x.x 或更高
```

### Mac 安装方法（直接下载安装包）

1. 打开 [nodejs.org](https://nodejs.org)
2. 点击 "LTS" 版本下载
3. 双击安装包，一路 Next 即可
4. 安装完成后重新打开终端，运行 `node --version` 验证

### Windows 安装方法

1. 打开 [nodejs.org](https://nodejs.org)
2. 点击 "LTS" 版本，下载 `.msi` 安装包
3. 双击安装，全部保持默认设置，点击 Next
4. 安装完成后打开 PowerShell，运行 `node --version`

### Linux（Ubuntu/Debian）安装方法

```bash
# 使用 NodeSource 官方源
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs

# 验证
node --version
```

---

## 第二步：安装 Claude Code

### 推荐方式（自动更新）

```bash
# Mac/Linux
curl -fsSL https://claude.ai/install.sh | bash

# Windows PowerShell
irm https://claude.ai/install.ps1 | iex
```

### 备用方式（npm 安装）

```bash
npm install -g @anthropic-ai/claude-code
```

### 验证安装

```bash
claude --version
# 应该显示版本号，例如：claude-code 1.x.x
```

---

## 第三步：配置 API 认证

### 方式一：使用 Claude.ai 账号（推荐新手）

```bash
# 运行 claude，会自动打开浏览器
claude

# 在浏览器里登录你的 Claude 账号（需要 Claude Pro 订阅）
# 授权成功后回到终端
```

### 方式二：使用 Anthropic API Key

```bash
# 1. 去 console.anthropic.com 获取 API Key
# 2. 设置环境变量

# Mac/Linux（临时）
export ANTHROPIC_API_KEY="your-api-key-here"

# Mac/Linux（永久，写入 ~/.zshrc 或 ~/.bashrc）
echo 'export ANTHROPIC_API_KEY="your-api-key-here"' >> ~/.zshrc
source ~/.zshrc

# Windows PowerShell（临时）
$env:ANTHROPIC_API_KEY = "your-api-key-here"

# Windows（永久）
[System.Environment]::SetEnvironmentVariable("ANTHROPIC_API_KEY", "your-api-key-here", "User")
```

---

## 第四步：验证完整安装

```bash
# 1. 创建一个测试文件夹
mkdir claude-test
cd claude-test

# 2. 启动 Claude Code
claude

# 3. 你应该看到这样的界面：
# ╭─────────────────────────────────────╮
# │ ✻ Welcome to Claude Code!           │
# │                                     │
# │   /help for help                    │
# │                                     │
# │ cwd: /path/to/claude-test           │
# ╰─────────────────────────────────────╯
# >

# 4. 输入一个简单问题测试
> 你好，请用中文回答我：1+1等于多少？

# 5. 如果 Claude 回答了，安装成功！
# 6. 输入 /exit 退出
```

---

## 🚨 常见错误与解决方法

### 错误1：`command not found: claude`

**原因**：安装路径没有加入 PATH 环境变量

**解决**：
```bash
# Mac/Linux
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# 然后重新运行
claude --version
```

### 错误2：`Node.js version too old`

**原因**：Node.js 版本低于 22

**解决**：
```bash
# 使用 nvm（Node版本管理器）
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
source ~/.zshrc
nvm install 22
nvm use 22
node --version  # 应该显示 v22.x.x
```

### 错误3：`Authentication failed`

**原因**：API Key 错误或账号没有权限

**解决**：
```bash
# 检查 API Key 是否设置
echo $ANTHROPIC_API_KEY

# 重新设置（注意引号）
export ANTHROPIC_API_KEY="sk-ant-xxxxxxxxxxxxxxxx"

# 或者重新用浏览器登录
claude /logout
claude
```

### 错误4：网络超时

**原因**：网络问题，可能需要代理

**解决**：
```bash
# 设置代理（如果你在使用 VPN 或代理）
export HTTPS_PROXY=http://127.0.0.1:7890
export HTTP_PROXY=http://127.0.0.1:7890
```

---

## 📁 重要目录说明

安装完成后，Claude Code 会创建以下目录：

```
~/.claude/                  # 全局配置目录
├── settings.json           # 全局设置
├── CLAUDE.md               # 全局 AI 指令（第05节会详细讲）
└── projects/               # 项目记忆存储
```

---

## ✅ 安装完成清单

完成本节后，确认以下项目：

- [ ] `node --version` 显示 22 或以上
- [ ] `npm --version` 正常显示
- [ ] `claude --version` 显示版本号
- [ ] 运行 `claude` 能进入交互界面
- [ ] Claude 能正常回答简单问题

---

## 📝 本节小结

1. Claude Code 需要 Node.js 22+ 作为运行环境
2. 安装命令：`curl -fsSL https://claude.ai/install.sh | bash`（Mac/Linux）
3. 两种认证方式：浏览器登录（推荐）或 API Key
4. 常见问题：PATH 未配置、Node 版本太旧、网络问题

---

## ✏️ 课后练习

1. 安装完成后，进入 claude 交互界面，让它写一首关于编程的小诗
2. 试着输入 `/help` 查看有哪些命令
3. 找到 `~/.claude/` 目录，看看里面有什么文件

---

## ➡️ 下一节

[第03节：第一个项目 →](../03-第一个项目/README.md)
