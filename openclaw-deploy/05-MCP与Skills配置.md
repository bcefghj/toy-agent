# 05 - MCP 服务器与 Skills 配置

## MCP 服务器概览

配置文件位置：`~/Desktop/20260302openclaw/config/mcporter.json`

在 `~/.openclaw/openclaw.json` 中引用：
```json
"env": {
  "MCPORTER_CONFIG": "/Users/daishanghao/Desktop/20260302openclaw/config/mcporter.json"
}
```

### 当前配置的 MCP 服务器

| 名称 | 类型 | 说明 |
|------|------|------|
| `minimax-mcp` | stdio (uvx) | MiniMax 编程助手 |
| `exa` | HTTP | Exa 搜索引擎 |
| `douyin` | HTTP (localhost:18070) | 抖音内容 MCP |
| `bilibili` | stdio (python) | B站内容 MCP |
| `arxiv` | stdio (python) | 学术论文搜索 |

### mcporter.json 完整配置

```json
{
  "mcpServers": {
    "minimax-mcp": {
      "command": "uvx minimax-coding-plan-mcp",
      "env": {
        "MINIMAX_API_KEY": "your-key",
        "MINIMAX_API_HOST": "https://api.minimaxi.com"
      }
    },
    "exa": {
      "baseUrl": "https://mcp.exa.ai/mcp"
    },
    "douyin": {
      "baseUrl": "http://localhost:18070/mcp"
    },
    "bilibili": {
      "command": "python",
      "args": ["-m", "bilibili_mcp"]
    },
    "arxiv": {
      "command": "python",
      "args": ["-m", "arxiv_mcp_server"]
    }
  },
  "imports": []
}
```

### 关于 douyin MCP

抖音 MCP 是 HTTP 服务，需要先在本机启动 18070 端口：

```bash
python -c "
from douyin_mcp_server.server import mcp
mcp.settings.host = '127.0.0.1'
mcp.settings.port = 18070
mcp.run(transport='streamable-http')
"
```

### MCP 注意事项

- `bilibili`、`arxiv` 只支持 **stdio 模式**，不要用 `baseUrl`
- 使用 `command` + `args` 配置 stdio，由 mcporter 按需启动进程
- 检查 MCP 状态：`mcporter list`（健康状态显示 healthy）

---

## Skills 安装

Skills 目录：`~/.openclaw/skills/`

### 已安装 Skills 数量
**85 个**（含 4 个自建 + 批量安装）

### 安装新 Skill

```bash
cd ~/.openclaw/skills/
npx clawhub@latest install --dir . <skill-slug>
```

### 遇到 VirusTotal 拦截

```bash
export CI=1
npx clawhub@latest install --dir . --force <skill-slug>
```

### 搜索 Skill slug

```bash
npx clawhub@latest search "关键词"
```

### 批量安装（避免限流，每隔 45s 安装一个）

```bash
bash ~/.openclaw/scripts/install-remaining-skills.sh
```

### 待安装的 Skills（限流过后）

```bash
cd ~/.openclaw/skills/ && export CI=1
for skill in agentmail discord-hub bear-notes camsnap spotify-player voice-call \
  research-paper-writer resume-builder interview-designer; do
  [ -d "$skill" ] || npx clawhub@latest install --dir . --force "$skill"
  sleep 45
done
```

### Skill slug 对照表

| 显示名 | 正确 slug |
|--------|-----------|
| search-x | `desearch-x-search` |
| docx | `word-docx` |
| apple-calendar | `apple-calendar-macos` |
| bird | `bird-twitter` |
| 论文/研究 | `research-paper-writer`, `agentarxiv`, `academic-deep-research` |
| 面试 | `interview-designer`, `resume-builder`, `resume-optimizer` |

---

## 查看 Skills 状态

```bash
openclaw skills
```

或在 OpenClaw Dashboard 中查看：
```bash
openclaw dashboard
```
