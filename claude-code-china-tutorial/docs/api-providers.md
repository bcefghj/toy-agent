# 国产 API 提供商列表

> 适合中国用户接入 Claude Code 的 API 提供商，无需翻墙或规避封号风险。

---

## 一、国内直连模型 API

### DeepSeek（推荐 ⭐⭐⭐⭐⭐）

| 项目 | 说明 |
|------|------|
| 官网 | https://platform.deepseek.com |
| Base URL | `https://api.deepseek.com` |
| 推荐模型 | `deepseek-chat`（通用），`deepseek-coder`（编程） |
| 价格 | 极低，约 $0.14/百万 token |
| 特点 | 国内直连，无需翻墙，编程能力强 |

**配置示例：**

```bash
export ANTHROPIC_API_KEY="sk-你的DeepSeek_KEY"
export ANTHROPIC_BASE_URL="https://api.deepseek.com"
export CLAUDE_MODEL="deepseek-chat"
```

---

### 阿里云百炼 / Qwen（推荐 ⭐⭐⭐⭐）

| 项目 | 说明 |
|------|------|
| 官网 | https://bailian.console.aliyun.com |
| Base URL | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| 推荐模型 | `qwen-max`，`qwen-plus` |
| 价格 | 有免费额度，按量付费 |
| 特点 | 稳定，中文能力强 |

**配置示例：**

```bash
export ANTHROPIC_API_KEY="sk-你的阿里云KEY"
export ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
export CLAUDE_MODEL="qwen-max"
```

---

### 智谱 AI / GLM（推荐 ⭐⭐⭐）

| 项目 | 说明 |
|------|------|
| 官网 | https://open.bigmodel.cn |
| Base URL | `https://open.bigmodel.cn/api/paas/v4` |
| 推荐模型 | `glm-4`，`glm-4-flash` |
| 价格 | 有免费额度 |
| 特点 | 国内直连，中文理解能力强 |

**配置示例：**

```bash
export ANTHROPIC_API_KEY="你的智谱KEY"
export ANTHROPIC_BASE_URL="https://open.bigmodel.cn/api/paas/v4"
export CLAUDE_MODEL="glm-4"
```

---

### 月之暗面 / Kimi

| 项目 | 说明 |
|------|------|
| 官网 | https://platform.moonshot.cn |
| Base URL | `https://api.moonshot.cn/v1` |
| 推荐模型 | `moonshot-v1-128k` |
| 价格 | 按量付费，有免费额度 |
| 特点 | 超长上下文，128K |

---

## 二、Claude 原版中转 API

> 通过第三方中转站访问真实的 Claude 模型，需要支付费用但可访问最新 Claude。

### 选择中转站注意事项

- 优先选择**国内备案**或**有口碑**的服务商
- 确认支持的模型版本（claude-3.5-sonnet、claude-3.7 等）
- 注意价格是否合理（通常是官方价格的 1-3 倍）
- 检查是否提供稳定的 SLA 保障

### 常见中转站配置方式

```bash
# 以某中转站为例（具体地址以服务商提供为准）
export ANTHROPIC_API_KEY="sk-你的中转站KEY"
export ANTHROPIC_BASE_URL="https://中转站域名/v1"
export CLAUDE_MODEL="claude-3-5-sonnet-20241022"
```

---

## 三、配置到 settings.json（永久生效）

编辑 `~/.claude/settings.json`：

```json
{
  "env": {
    "ANTHROPIC_API_KEY": "sk-你的API_KEY",
    "ANTHROPIC_BASE_URL": "https://api.deepseek.com",
    "CLAUDE_MODEL": "deepseek-chat"
  }
}
```

这样每次启动 Claude Code 都会自动使用这个配置。

---

## 四、多模型切换技巧

可以在 `~/.zshrc` 中设置多个别名，方便切换：

```bash
# 使用 DeepSeek
alias claude-ds='ANTHROPIC_BASE_URL=https://api.deepseek.com ANTHROPIC_API_KEY=sk-你的KEY CLAUDE_MODEL=deepseek-chat claude'

# 使用 Qwen
alias claude-qwen='ANTHROPIC_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1 ANTHROPIC_API_KEY=sk-你的KEY CLAUDE_MODEL=qwen-max claude'
```

---

*更新时间：2026年3月*
