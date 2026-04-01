# OpenClaw 部署指南

OpenClaw AI 助手完整部署文档，涵盖飞书机器人和 iMessage 两个通道的配置、模型接入与故障排查。

## 适用环境

- macOS（Apple Silicon M 系列）
- Node.js 22
- Homebrew
- OpenClaw 版本：2026.3.11+

## 文档结构

```
openclaw-deploy/
├── README.md                  # 总览与快速索引（本文件）
├── 01-安装与初始化.md           # OpenClaw 安装、网关启动
├── 02-iMessage配置.md          # iMessage 通道完整配置
├── 03-飞书配置.md               # 飞书机器人完整配置
├── 04-模型配置.md               # MiniMax 模型接入设置
├── 05-MCP与Skills配置.md       # MCP 服务器 + Skills 安装
├── 06-故障排查.md               # 常见问题与排查手册
└── config/
    ├── openclaw.json           # 主配置文件模板（需填入你的 Key）
    └── mcporter.json           # MCP 服务器配置模板
```

## 快速开始

### 第一步：安装 OpenClaw

```bash
npm install -g openclaw
openclaw setup
```

### 第二步：配置通道

- **飞书**：参见 [03-飞书配置.md](./03-飞书配置.md)
- **iMessage**：参见 [02-iMessage配置.md](./02-iMessage配置.md)

### 第三步：填写配置文件

复制 `config/openclaw.json` 到 `~/.openclaw/openclaw.json`，替换以下占位符：

| 占位符 | 说明 |
|--------|------|
| `YOUR_MINIMAX_API_KEY_HERE` | MiniMax 平台 API Key |
| `YOUR_FEISHU_APP_ID` | 飞书应用 App ID |
| `YOUR_FEISHU_APP_SECRET` | 飞书应用 App Secret |
| `+86YOUR_PHONE_NUMBER` | iMessage 白名单手机号（E.164 格式） |
| `YOUR_GATEWAY_TOKEN_HERE` | 网关鉴权 Token（自定义随机字符串） |

### 第四步：启动网关

```bash
openclaw gateway install --force
openclaw gateway status
```

## 快速命令参考

```bash
# 查看网关状态
openclaw gateway status

# 重启网关
openclaw gateway restart

# 查看通道状态
openclaw channels status

# 实时查看日志
openclaw logs --follow

# 查看当前会话
openclaw sessions

# 健康检查
openclaw doctor --repair
```

## 当前支持的 MCP 服务器

| 名称 | 说明 |
|------|------|
| minimax-mcp | MiniMax 编程助手 |
| exa | Exa 网络搜索 |
| douyin | 抖音内容 MCP（需本地启动 18070 端口） |
| bilibili | B 站内容 MCP |
| arxiv | 学术论文搜索 |

## 注意事项

- `config/` 下的 JSON 文件为**模板**，其中的 Key 均为占位符，请勿将真实 Key 提交到 Git
- 建议将 `~/.openclaw/openclaw.json`（含真实 Key 的版本）加入 `.gitignore`
- iMessage 通道需要在「系统设置 → 隐私与安全性 → 完全磁盘访问权限」中授权 Terminal、imsg、Node.js
