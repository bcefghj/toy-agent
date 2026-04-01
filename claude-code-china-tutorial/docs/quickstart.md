# 5 分钟快速上手（新手必看）

> 最简单的路径：10 分钟内让 Claude Code 在你的电脑上跑起来。

---

## 选择你的路径

### 路径 A：完全不想折腾（使用国产 API）⭐ 推荐新手

**耗时：约 10 分钟，无需翻墙**

1. 去 [platform.deepseek.com](https://platform.deepseek.com) 注册账号
2. 创建一个 API Key，充值 10 元备用
3. 按照下面的安装步骤操作

### 路径 B：想用最强的 Claude（订阅官方会员）

**耗时：约 30-60 分钟，需要稳定翻墙**

1. 准备好美国 IP
2. 按照 [订阅会员教程](subscribe-guide.md) 开通 Pro/Max
3. 按照下面的安装步骤操作

---

## 安装步骤（macOS）

### 第一步：检查 Node.js

打开终端（Terminal），输入：

```bash
node -v
```

如果显示版本号（如 `v20.0.0`），跳到第二步。

如果显示「command not found」，去 [nodejs.org](https://nodejs.org) 下载安装 LTS 版本。

---

### 第二步：安装 Claude Code

```bash
# 切换到国内镜像（加速下载）
npm config set registry https://registry.npmmirror.com

# 安装 Claude Code
npm install -g @anthropic-ai/claude-code

# 验证安装
claude --version
```

看到版本号说明安装成功！

---

### 第三步：配置 API（路径 A - 国产 API）

```bash
# 设置 DeepSeek API（替换为你的真实 Key）
echo 'export ANTHROPIC_API_KEY="sk-你的DeepSeek_KEY"' >> ~/.zshrc
echo 'export ANTHROPIC_BASE_URL="https://api.deepseek.com"' >> ~/.zshrc
echo 'export CLAUDE_MODEL="deepseek-chat"' >> ~/.zshrc

# 使配置生效
source ~/.zshrc
```

### 第三步：配置 API（路径 B - 官方 Claude）

确保网络已连接美国 IP，然后：

```bash
# 登录 Claude 账号
claude login
```

按提示在浏览器中完成登录。

---

### 第四步：设置中文

```bash
claude config set -g language Chinese
```

---

### 第五步：开始使用！

```bash
# 随便进入一个目录
mkdir ~/test-project && cd ~/test-project

# 启动 Claude Code
claude
```

看到提示符后，用中文输入你想做的事：

```
帮我写一个 Python 脚本，读取当前目录下所有 .txt 文件并统计单词数
```

Claude 会自动生成代码并询问是否执行。

---

## 你的第一个任务

试试这些入门任务：

```bash
# 任务 1：让 Claude 自我介绍
claude "你是什么，能帮我做什么？"

# 任务 2：生成一个简单脚本
claude "写一个 shell 脚本，显示当前目录下所有文件的大小"

# 任务 3：分析代码
claude "分析一下这个项目，给我一个概述"
```

---

## 遇到问题？

| 问题 | 解决方法 |
|------|----------|
| `command not found: claude` | 重新运行安装命令 |
| API 连接失败 | 检查 Key 和 BASE_URL 是否正确 |
| 登录失败 | 使用 API Key 方式而非登录方式 |
| 速度很慢 | 检查网络，或换更快的 API 提供商 |

更多问题查看 [FAQ](../README.md#9-常见问题-faq)

---

*下一步：[了解中文设置](../README.md#7-中文语言设置) | [防封号指南](anti-ban.md) | [Use Computer 教程](use-computer.md)*
