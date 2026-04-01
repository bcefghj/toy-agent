# 第10节：Hooks 自动化

> 让 Claude Code 在特定时机自动执行任务，打造个性化工作流

---

## 🎯 本节目标

- 理解 Hooks 的工作机制
- 配置常用的生命周期钩子
- 实现自动化工作流

---

## 🪝 什么是 Hooks？

### 类比理解

```
普通餐厅（没有 Hooks）：
顾客点菜 → 厨师做菜 → 上菜

有 Hooks 的餐厅：
顾客点菜
  ↓ [钩子：点菜后自动通知厨房备料]
厨师做菜
  ↓ [钩子：做完自动通知服务员]
上菜
  ↓ [钩子：上菜后自动打印小票]
```

**Hooks 就是在 Claude Code 工作流的特定时间点，自动触发你预设的操作。**

---

## 📌 Hook 事件类型（25+ 种）

### 会话级别

| 事件 | 触发时机 |
|------|---------|
| `SessionStart` | 会话开始时 |
| `SessionEnd` | 会话结束时 |

### 工具调用级别

| 事件 | 触发时机 |
|------|---------|
| `PreToolUse` | Claude 使用工具**之前** |
| `PostToolUse` | Claude 使用工具**之后** |
| `PostToolUseFailure` | 工具调用**失败**后 |

### 用户交互级别

| 事件 | 触发时机 |
|------|---------|
| `UserPromptSubmit` | 你发送消息时 |
| `PermissionRequest` | Claude 申请权限时 |
| `Notification` | 有通知要显示时 |

### 环境变化级别

| 事件 | 触发时机 |
|------|---------|
| `FileChanged` | 文件被修改时 |
| `CwdChanged` | 工作目录改变时 |

### 上下文管理

| 事件 | 触发时机 |
|------|---------|
| `PreCompact` | 压缩上下文之前 |
| `PostCompact` | 压缩上下文之后 |

---

## ⚙️ 配置 Hooks

### 配置文件位置

```
~/.claude/settings.json      # 全局 Hooks（所有项目）
.claude/settings.json        # 项目级 Hooks（当前项目）
```

### 基本结构

```json
{
  "hooks": {
    "EventName": [
      {
        "matcher": "条件匹配器（可选）",
        "hooks": [
          {
            "type": "command",
            "command": "要执行的 shell 命令"
          }
        ]
      }
    ]
  }
}
```

---

## 🔥 实用 Hooks 配置示例

### 示例1：每次修改文件后自动格式化

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "npm run format 2>/dev/null || true",
            "description": "自动格式化修改的文件"
          }
        ]
      }
    ]
  }
}
```

### 示例2：会话开始时显示项目状态

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "echo '📊 当前分支:' && git branch --show-current && echo '📝 未提交的文件:' && git status --short"
          }
        ]
      }
    ]
  }
}
```

### 示例3：运行命令后自动运行测试

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "if [ -f package.json ]; then npm test --passWithNoTests 2>&1 | tail -5; fi",
            "description": "代码变更后自动运行测试"
          }
        ]
      }
    ]
  }
}
```

### 示例4：阻止危险操作（PreToolUse 拦截）

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "echo \"$CLAUDE_TOOL_INPUT\" | grep -q 'rm -rf' && echo 'BLOCKED: 危险命令被拦截！' && exit 1 || exit 0",
            "description": "阻止 rm -rf 命令"
          }
        ]
      }
    ]
  }
}
```

### 示例5：桌面通知（长任务完成时）

```json
{
  "hooks": {
    "SessionEnd": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "osascript -e 'display notification \"Claude Code 任务完成！\" with title \"Claude Code\"' 2>/dev/null || notify-send 'Claude Code' '任务完成！' 2>/dev/null || true"
          }
        ]
      }
    ]
  }
}
```

### 示例6：自动提交 Git

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "git diff --quiet || (git add -A && git commit -m 'auto: Claude Code changes at '$(date '+%Y-%m-%d %H:%M:%S'))"
          }
        ]
      }
    ]
  }
}
```

---

## 🧠 高级 Hooks：LLM 提示型 Hook

不只是 shell 命令，还可以让另一个 AI 来处理！

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "prompt",
            "prompt": "检查刚才修改的代码是否有安全漏洞。如果发现问题，输出警告信息；如果没问题，输出'安全检查通过'。",
            "description": "AI 安全代码审查"
          }
        ]
      }
    ]
  }
}
```

---

## 📋 Hook 命令中的环境变量

在 Hook 命令中，可以使用这些变量：

| 变量 | 内容 |
|------|------|
| `$CLAUDE_TOOL_NAME` | 当前使用的工具名 |
| `$CLAUDE_TOOL_INPUT` | 工具的输入参数（JSON） |
| `$CLAUDE_TOOL_OUTPUT` | 工具的输出结果（JSON） |
| `$CLAUDE_SESSION_ID` | 当前会话 ID |

```bash
# 示例：记录所有文件操作日志
echo "[$(date)] $CLAUDE_TOOL_NAME: $CLAUDE_TOOL_INPUT" >> ~/.claude/activity.log
```

---

## 🔧 用 /hooks 命令查看配置

```bash
claude

# 在 Claude 界面中
/hooks

# 会显示所有已配置的 Hooks
```

---

## 🎯 实战：打造个人开发工作流

综合运用多个 Hooks，创建完整的自动化工作流：

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [{
          "type": "command",
          "command": "echo '=== 开发会话开始 ===' && date && git status --short && echo '=== 准备就绪 ==='"
        }]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "prettier --write $CLAUDE_TOOL_INPUT 2>/dev/null || true",
            "description": "自动格式化"
          }
        ]
      },
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "npm test --passWithNoTests 2>&1 | grep -E '(PASS|FAIL|Tests:)' || true",
            "description": "快速测试反馈"
          }
        ]
      }
    ],
    "SessionEnd": [
      {
        "hooks": [{
          "type": "command",
          "command": "echo '=== 会话结束 ===' && git diff --stat && echo '是否提交？(需要手动)'"
        }]
      }
    ]
  }
}
```

---

## 📝 本节小结

1. Hooks = 在 Claude Code 工作流特定节点自动执行的命令
2. 类型：`command`（shell 命令）、`prompt`（AI 处理）
3. 常用场景：代码格式化、测试、Git 提交、危险操作拦截、通知
4. 配置文件：`~/.claude/settings.json`（全局）或 `.claude/settings.json`（项目）

---

## ✏️ 课后练习

1. 配置一个 Hook：每次 Claude 修改文件后，自动运行 `git diff` 显示变化
2. 配置一个 `PreToolUse` Hook，记录 Claude 执行的所有 bash 命令到日志文件
3. 思考：如果你要实现"每天自动备份项目"，应该用什么 Hook 事件？

---

## ➡️ 下一节

[第11节：多文件项目实战 →](../11-多文件项目实战/README.md)
