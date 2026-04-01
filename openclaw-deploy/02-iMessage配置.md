# 02 - iMessage 通道配置

## 架构说明

```
[手机 +8613296886603]
        ↓  发送 iMessage
[Mac Messages.app]
        ↓  imsg 读取 chat.db
[OpenClaw Gateway]
        ↓  调用 MiniMax API
[AI 生成回复]
        ↓  osascript / imsg 发送
[手机收到回复]
```

## 第一步：系统权限设置（关键！）

打开 **系统设置 → 隐私与安全性 → 完全磁盘访问权限**，添加以下三个程序：

| 程序 | 路径 |
|------|------|
| Terminal | `/Applications/Utilities/Terminal.app` |
| imsg | `/usr/local/bin/imsg` |
| Node.js | `/opt/homebrew/opt/node@22/bin/node` |

> **添加方法**：点击 `+` → 按 `Cmd+Shift+G` → 输入路径 → 选择文件 → 确保开关开启

添加完成后执行：
```bash
openclaw gateway restart
```

## 第二步：openclaw.json 配置

在 `~/.openclaw/openclaw.json` 的 `channels` 字段下添加：

```json
"channels": {
  "imessage": {
    "enabled": true,
    "dmPolicy": "allowlist",
    "allowFrom": ["+8613296886603", "+8618130074633"],
    "groupPolicy": "disabled"
  }
}
```

| 字段 | 说明 |
|------|------|
| `enabled` | 是否启用 iMessage 通道 |
| `dmPolicy` | `allowlist` 只回复白名单，`open` 回复所有人 |
| `allowFrom` | 白名单手机号（E.164 格式，如 `+8613xxxxxxxxx`） |
| `groupPolicy` | `disabled` 不响应群聊 |

## 第三步：验证通道状态

```bash
openclaw channels status
# 应看到：iMessage default: enabled, configured, running
```

实时监听消息测试：
```bash
/usr/local/bin/imsg watch
# 从手机发一条消息，应立即显示 [recv] +86xxx: 内容
```

## 关于 PhoneNumberKit 资源包问题

若日志出现以下错误：
```
PhoneNumberKit/resource_bundle_accessor.swift:12: Fatal error: could not load resource bundle
```

**修复方法**：创建空的资源包目录
```bash
mkdir -p /private/tmp/imsg/.build/arm64-apple-macosx/release/PhoneNumberKit_PhoneNumberKit.bundle
```

然后重启网关：
```bash
openclaw gateway restart
```

## 防止循环消息

若用自己的 Apple ID 测试，AI 回复会被自己的设备再次检测到，形成循环。

**解决方案（已配置）**：使用 `allowlist` 模式，只允许特定手机号发起对话。这样 AI 自己发出的消息不会触发新的回复。

```json
"imessage": {
  "dmPolicy": "allowlist",
  "allowFrom": ["+8613296886603"]
}
```

## 清除旧会话（模型切换后须做）

切换模型后，旧会话的历史上下文中可能有模型信息残留，导致 AI 仍报告旧模型名称。

```bash
# 查看会话列表
openclaw sessions

# 删除主会话文件（替换为实际的 sessionId）
rm ~/.openclaw/agents/main/sessions/<sessionId>.jsonl

# 从 sessions.json 中删除对应条目
node -e "
const fs = require('fs');
const p = require('os').homedir() + '/.openclaw/agents/main/sessions/sessions.json';
const d = JSON.parse(fs.readFileSync(p,'utf8'));
delete d['agent:main:main'];
fs.writeFileSync(p, JSON.stringify(d, null, 2));
console.log('done');
"

# 重启网关
openclaw gateway restart
```

下次发消息时会自动创建全新会话，使用当前配置的模型。

## 常用排查命令

```bash
# 查看 iMessage 相关日志（实时）
tail -f /tmp/openclaw/openclaw-$(date +%Y-%m-%d).log | grep -i imessage

# 查看最近的聊天列表
/usr/local/bin/imsg chats

# 测试数据库访问
sqlite3 ~/Library/Messages/chat.db "SELECT COUNT(*) FROM message"
```
