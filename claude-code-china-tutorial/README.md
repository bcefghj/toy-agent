# 🚀 Claude Code 中国用户最简单入门教程

> 面向中国新手用户的 Claude Code 完整使用指南，涵盖注册、防封、充值、中文配置到 Use Computer 控制电脑。

---

## 📑 目录

1. [Claude Code 是什么？](#1-claude-code-是什么)
2. [中国用户使用方案选择](#2-中国用户使用方案选择)
3. [方案一：使用国产 API（最简单）](#3-方案一使用国产-api最简单)
4. [方案二：订阅官方会员（Pro / Max）](#4-方案二订阅官方会员pro--max)
5. [防封号指南](#5-防封号指南)
6. [Claude Code 安装与基本使用](#6-claude-code-安装与基本使用)
7. [中文语言设置](#7-中文语言设置)
8. [Use Computer：让 Claude 操控你的 Mac](#8-use-computer让-claude-操控你的-mac)
9. [常见问题 FAQ](#9-常见问题-faq)

---

## 1. Claude Code 是什么？

Claude Code 是 Anthropic 推出的 **AI 编程命令行工具（CLI）**，直接在终端中运行，能帮你：

- 自动生成代码、修复 Bug
- 阅读并分析整个项目结构
- 生成 Shell 脚本、Docker 配置
- 操控电脑桌面（Use Computer 功能）

**核心优势：**
- 支持 200K 超长上下文，理解整个项目
- SWE-bench 编程基准测试全球排名第一
- 支持 macOS / Linux / Windows（WSL）

---

## 2. 中国用户使用方案选择

中国用户有两种主流方案：

| 方案 | 难度 | 费用 | 稳定性 | 推荐人群 |
|------|------|------|--------|----------|
| **国产 API 接入** | ⭐ 简单 | 低（按量付费） | 高 | 新手、开发者 |
| **订阅官方会员** | ⭐⭐⭐ 较复杂 | 高（$20-$250/月） | 中（需防封） | 重度用户 |

**新手强烈推荐方案一（国产 API）**，无需担心封号，配置简单。

---

## 3. 方案一：使用国产 API（最简单）

### 支持接入 Claude Code 的国产/中转 API

| 服务 | 支持模型 | 特点 |
|------|----------|------|
| **DeepSeek** | deepseek-chat / coder | 国内直连，性价比最高 |
| **阿里云百炼 (Qwen)** | qwen-max 等 | 稳定，有免费额度 |
| **智谱 AI (GLM)** | glm-4 等 | 国内直连 |
| **国内 Claude 中转站** | claude-3.5/3.7 等 | 用国内 API 访问 Claude 原版 |

### 配置步骤

**第一步：获取 API Key**

以 DeepSeek 为例：
1. 访问 [platform.deepseek.com](https://platform.deepseek.com)
2. 注册账号 → API Keys → 创建新 Key
3. 复制 Key（形如 `sk-xxxxxxxxxxxx`）

**第二步：配置环境变量**

macOS / Linux 用户，在终端执行：

```bash
export ANTHROPIC_API_KEY="sk-你的API_KEY"
export ANTHROPIC_BASE_URL="https://api.deepseek.com"
export CLAUDE_MODEL="deepseek-chat"
```

要永久生效，添加到 `~/.zshrc` 或 `~/.bash_profile`：

```bash
echo 'export ANTHROPIC_API_KEY="sk-你的KEY"' >> ~/.zshrc
echo 'export ANTHROPIC_BASE_URL="https://api.deepseek.com"' >> ~/.zshrc
echo 'export CLAUDE_MODEL="deepseek-chat"' >> ~/.zshrc
source ~/.zshrc
```

**第三步：直接启动 Claude Code**

```bash
claude
```

### 主流 API Base URL 参考

```
# DeepSeek
ANTHROPIC_BASE_URL=https://api.deepseek.com

# 阿里云百炼 (Qwen)
ANTHROPIC_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

# 智谱 AI
ANTHROPIC_BASE_URL=https://open.bigmodel.cn/api/paas/v4

# 各类 Claude 中转站（自行搜索或参考 docs/api-providers.md）
ANTHROPIC_BASE_URL=https://你的中转站地址
```

---

## 4. 方案二：订阅官方会员（Pro / Max）

### 会员价格（2026年）

| 套餐 | 月付 | 适合人群 |
|------|------|----------|
| Claude Pro | $20/月 | 普通用户 |
| Claude Max 5x | $100/月 | 重度用户 |
| Claude Max 20x | $200/月 | 专业/团队用户 |

### 开通方法（苹果礼品卡方式，最简单）

> 详见 [docs/subscribe-guide.md](docs/subscribe-guide.md)

**简要流程：**

1. 注册/切换至**美区 Apple ID**
2. 在支付宝搜索 **PockytShop** 小程序，购买美区 App Store 礼品卡
3. 在 iPhone 的 App Store 充值礼品卡
4. 下载 **Claude App**（by Anthropic）
5. 登录 Claude 账号 → 选择套餐 → 苹果内购完成订阅

### 更便宜的方式（尼日利亚区）

- 约 $12/月（原价约 6 折）
- 闲鱼搜索「尼日利亚 App Store 礼品卡」
- 需要注册尼日利亚区 Apple ID

### 网络要求（重要！）

订阅官方会员**必须使用稳定的美国 IP**：
- 推荐：静态住宅 IP（非机场共享 IP）
- 避免：数据中心 IP、频繁切换节点

---

## 5. 防封号指南

> 详见 [docs/anti-ban.md](docs/anti-ban.md)

### 封号主要原因

| 原因 | 占比 |
|------|------|
| 使用共享/数据中心 IP | ~60% |
| 设备指纹泄露（中文系统、北京时区） | ~25% |
| 账号异常行为（频繁调用、多人共用） | ~15% |

### 防封核心策略

1. **使用静态住宅 IP**（独享，非共享机场节点）
2. **指纹浏览器隔离**：推荐 AdsPower 或 GoLogin
3. **新账号养号**：注册后第一天只登录不使用
4. **固定 IP 不切换**：一个账号绑定一个固定 IP
5. **苹果内购订阅**：比信用卡订阅更安全

### 被封后怎么办

1. **申诉**：发邮件至 support@anthropic.com，成功率约 20%
2. **退款**：通过苹果 App Store 申请退款，成功率约 80%
3. **切换方案**：改用国产 API 接入，彻底规避封号风险

---

## 6. Claude Code 安装与基本使用

### 安装

**方式一：一键安装（推荐）**

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**方式二：npm 安装**

```bash
# 国内用户先切换镜像
npm config set registry https://registry.npmmirror.com

# 安装
npm install -g @anthropic-ai/claude-code

# 验证
claude --version
```

### 基本使用

```bash
# 进入你的项目目录
cd /path/to/your/project

# 启动 Claude Code
claude

# 或者直接传入任务
claude "帮我写一个 Python 爬虫"
```

### 常用命令

| 命令 | 说明 |
|------|------|
| `claude` | 启动交互模式 |
| `claude "任务描述"` | 直接执行任务 |
| `/help` | 查看帮助 |
| `/config` | 打开配置 |
| `/memory` | 管理记忆 |
| `/clear` | 清除对话 |
| `Ctrl+C` | 中断当前操作 |

---

## 7. 中文语言设置

### 方法一：命令行设置（推荐）

```bash
claude config set -g language Chinese
```

### 方法二：修改配置文件

编辑 `~/.claude/settings.json`：

```json
{
  "language": "Chinese"
}
```

### 方法三：在对话中设置记忆

在 Claude Code 中输入：

```
/memory add 请始终用中文回复我，代码注释也用中文。
```

### 方法四：CLAUDE.md 文件

在项目根目录创建 `CLAUDE.md`，写入：

```markdown
## 语言规范
- 所有回复使用中文
- 代码注释使用中文
- 错误提示使用中文解释
```

---

## 8. Use Computer：让 Claude 操控你的 Mac

### 什么是 Use Computer？

Use Computer 是 Claude Code 的**桌面自动化功能**，让 Claude 能像人一样：

- 移动鼠标、点击按钮
- 输入键盘文字
- 截图识别屏幕内容
- 打开应用、浏览网页
- 操作任意 GUI 界面

### 开启要求

- 需要 **Claude Pro 或 Max** 订阅
- 安装 **Claude Code Desktop**（桌面版）
- macOS 需要授权「辅助功能」和「屏幕录制」权限

### 安装 Claude Code Desktop

访问 [claude.ai/download](https://claude.ai/download) 下载 macOS 桌面版。

### 授权 macOS 权限

1. 系统设置 → 隐私与安全性
2. 辅助功能 → 添加 Claude Code ✓
3. 屏幕录制 → 添加 Claude Code ✓

### 使用示例

启动后在终端输入：

```bash
# 启动远程控制会话
claude remote-control

# 或直接告诉 Claude 要做的事
claude "打开 Safari，搜索今天的天气"
claude "截图并告诉我屏幕上显示了什么"
claude "帮我打开终端并运行 ls -la"
```

### 安全注意事项

- Use Computer 功能是 **Beta 版本**
- 建议在**独立虚拟机**中测试高风险操作
- 不要让 Claude 访问包含密码的界面
- 可随时按 `Ctrl+C` 中断操作

---

## 9. 常见问题 FAQ

**Q: 国内用 Claude Code 一定要翻墙吗？**

A: 使用国产 API 方案（如 DeepSeek）**不需要翻墙**。使用官方 Claude API 需要稳定的网络访问。

**Q: DeepSeek API 能完全替代 Claude 吗？**

A: 对于大多数编程任务接近，但 Claude 在复杂推理和代码理解上仍有优势。

**Q: 用苹果礼品卡充值安全吗？**

A: 官方渠道安全，注意只买「App Store & iTunes」类型的礼品卡，严格分区，不可跨区使用。

**Q: 封号了还能重新注册吗？**

A: 可以用新邮箱重新注册，但需要使用干净的 IP 和设备指纹。

**Q: Claude Code 支持 Windows 吗？**

A: 支持，但需要通过 WSL（Windows Subsystem for Linux）使用。

---

## 📚 更多文档

- [国产 API 提供商列表](docs/api-providers.md)
- [订阅会员详细教程](docs/subscribe-guide.md)
- [防封号完整指南](docs/anti-ban.md)
- [Use Computer 详细教程](docs/use-computer.md)

---

## 🤝 贡献

欢迎提交 Issue 和 PR，帮助更多中国用户使用 Claude Code！

---

*本教程持续更新，最后更新：2026年3月*
