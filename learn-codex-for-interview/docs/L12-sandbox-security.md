# L12 — 沙箱安全：本地执行 + 云端推理的设计哲学

> **核心口号**：*"你的代码在本地，AI 的推理在云端——这个分离是 Codex 最聪明的设计决策。"*

---

## 混合架构：为什么这样设计？

```
┌────────────────────────────────────────────────────────┐
│              Codex 的混合执行架构                      │
│                                                        │
│  你的电脑（本地）            OpenAI 云端               │
│  ┌─────────────────┐         ┌──────────────────┐     │
│  │                 │         │                  │     │
│  │  Codex CLI      │◄───────►│  GPT-4o / o4     │     │
│  │  ├── 读写文件   │  上下文  │  （推理、决策）  │     │
│  │  ├── 运行命令   │  ←→ →→  │                  │     │
│  │  ├── 沙箱控制   │  结果    │  ✅ 智能在这里   │     │
│  │  └── 权限管理   │         │                  │     │
│  │                 │         └──────────────────┘     │
│  │  ✅ 执行在这里  │                                   │
│  └─────────────────┘                                   │
│                                                        │
│  代码库在本地，从不完整上传到云端                      │
│  只有相关的"上下文片段"发送到 OpenAI                   │
└────────────────────────────────────────────────────────┘
```

**为什么这样设计？**

1. **安全性**：完整代码库不离开你的机器
2. **速度**：本地执行（读文件、跑命令）不经过网络
3. **成本**：只发必要上下文，不是整个代码库
4. **控制**：你始终控制执行环境

---

## 沙箱三层防护详解

### 第一层：文件系统隔离

```bash
# Codex 默认只能访问你启动时所在的目录
cd /Users/me/my-project
codex
# Codex 只能读写 /Users/me/my-project/ 下的文件

# Codex 无法访问：
# ~/.ssh/id_rsa          （你的 SSH 私钥）
# ~/.aws/credentials     （AWS 密钥）
# /etc/passwd            （系统文件）
# 其他项目目录

# 在 .codexignore 里进一步排除敏感文件：
echo ".env" >> .codexignore
echo "*.pem" >> .codexignore
echo "secrets/" >> .codexignore
```

### 第二层：网络访问控制

```json
// ~/.codex/config.json
{
  "sandbox": {
    "network": {
      "allowedHosts": [
        "api.github.com",
        "pypi.org",
        "registry.npmjs.org"
      ],
      "blockedHosts": [
        "*"  // 默认阻止所有，只允许白名单
      ]
    }
  }
}
```

这防止了：
- 代码被发送到未知服务器
- 恶意代码通过网络窃取数据

### 第三层：命令执行控制

```
Codex 内置的命令安全检查：

✅ 允许的命令类型：
  - python, pytest, npm, pip（开发工具）
  - git status/add/commit（版本控制）
  - ls, cat, grep（文件查看）
  - curl（网络请求，受网络控制）

⚠️  需要用户确认（在 suggest/auto-edit 模式）：
  - rm（删除文件）
  - chmod（权限修改）
  - 任何带 sudo 的命令

❌ 高风险命令会触发警告：
  - rm -rf /（系统级删除）
  - 格式化命令
```

---

## 数据安全：什么发送给 OpenAI？

这是企业用户最关心的问题：

```
发送给 OpenAI 的（通过 API）：
  ✅ 你输入的任务描述
  ✅ 相关代码片段（不是全部代码库）
  ✅ 工具执行结果（如 pytest 输出）
  ✅ 目录结构信息

不发送给 OpenAI 的：
  ❌ .env 文件（你设置了 .codexignore）
  ❌ 完整代码库（只发相关片段）
  ❌ 数据库的真实数据
  ❌ SSH 密钥、证书

OpenAI 数据政策：
  - API 调用的数据不用于训练（除非你选择 opt-in）
  - 企业用户有额外的数据隔离保证
```

---

## 企业安全配置示例

```json
// ~/.codex/config.json（企业级配置）
{
  "model": "codex-mini-latest",
  "approvalMode": "auto-edit",
  "sandbox": {
    "filesystem": {
      "allowedPaths": ["./"],
      "readonlyPaths": [".env.example", "README.md"]
    },
    "network": {
      "allowedHosts": ["api.github.com", "pypi.org"]
    }
  },
  "privacy": {
    "excludePatterns": [
      ".env", "*.pem", "*.key", "secrets/**",
      "credentials.json", "*.p12"
    ]
  },
  "audit": {
    "logFile": "./codex-audit.log",
    "logLevel": "info"
  }
}
```

---

## 面试题

1. **Codex 采用了什么样的执行架构？为什么这样设计？**
   > 本地执行 + 云端推理的混合架构。本地执行（文件操作、命令运行）保证代码安全不离开本机，且速度快；云端推理利用强大的 GPT 模型做决策。这样兼顾了安全性、性能和智能水平。

2. **如果公司的代码很敏感，能用 Codex 吗？如何保证安全？**
   > 可以用，措施：① .codexignore 排除敏感文件 ② 网络白名单控制数据流向 ③ API 数据默认不用于训练 ④ 使用 Enterprise 计划获得额外数据隔离 ⑤ 配置 audit log 审计所有操作。

3. **沙箱如何防止恶意代码通过 Codex 窃取数据？**
   > 三层防护：文件系统隔离（只能访问项目目录）、网络访问控制（只允许白名单域名）、命令执行限制（高危命令需确认或被阻止）。即使模型被"注入"了恶意指令，沙箱也能阻止危险操作。

---

## 本课小结

```
✅ 混合架构：本地执行 + 云端推理（兼顾安全和智能）
✅ 三层沙箱：文件隔离 + 网络控制 + 命令限制
✅ 数据安全：代码不完整上传，API 默认不用于训练
✅ .codexignore：排除敏感文件
✅ 企业配置：audit log + 文件/网络白名单
```

---

➡️ 下一课：[L13 — 工具对比：Codex vs Claude Code](./L13-comparison.md)
