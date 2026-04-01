# 第06节：权限管理与安全

> 理解 Claude Code 的权限系统，安全使用 AI 工具

---

## 🎯 本节目标

- 理解 Claude Code 的权限系统
- 学会配置不同级别的权限
- 知道哪些操作要谨慎

---

## 🔒 为什么需要权限管理？

Claude Code 能直接操作你的电脑：
- 读写任意文件
- 执行 shell 命令
- 访问网络

如果 Claude 误解了你的指令，可能会：
- 删除重要文件
- 修改错误的代码
- 执行危险命令

**权限系统是安全网！**

---

## 📋 权限类型

### 1. 工具权限（Tool Permissions）

Claude Code 使用"工具"来执行操作，每种工具有不同的权限级别：

| 工具 | 功能 | 默认需要确认 |
|------|------|------------|
| `Read` | 读取文件 | ❌ 不需要 |
| `Write` | 创建/修改文件 | ✅ 需要 |
| `Edit` | 编辑文件内容 | ✅ 需要 |
| `Bash` | 执行 shell 命令 | ✅ 需要 |
| `WebFetch` | 访问网络 | ✅ 需要 |

### 2. 权限级别

```
级别1（最安全）：每次操作都询问
    ↓
级别2（平衡）：会话内记住你的选择
    ↓
级别3（高效）：预先配置允许的工具
    ↓
级别4（危险）：跳过所有权限检查
```

---

## ⚙️ 配置权限的方式

### 方式1：交互式确认（默认）

每次 Claude 想执行操作时都会询问你：

```
╭────────────────────────────────────────╮
│ Claude wants to run a bash command:    │
│                                        │
│  $ npm install express                 │
│                                        │
│  [y] Yes  [n] No  [a] Always  [d] Detail │
╰────────────────────────────────────────╯
```

- `y` — 允许这一次
- `n` — 拒绝
- `a` — 本次会话内全部允许这类操作
- `d` — 查看详情（完整命令是什么）

### 方式2：配置文件预设权限

在 `.claude/settings.json` 中配置：

```json
{
  "permissions": {
    "allow": [
      "Read",
      "Write",
      "Edit",
      "Bash(npm install *)",
      "Bash(npm run *)",
      "Bash(git *)"
    ],
    "deny": [
      "Bash(rm -rf *)",
      "Bash(sudo *)"
    ]
  }
}
```

### 方式3：启动参数

```bash
# 允许特定工具（不询问）
claude --allowedTools "Read,Write,Edit,Bash"

# 危险模式（跳过所有权限检查，慎用！）
claude --dangerously-skip-permissions
```

---

## 🛡️ 安全最佳实践

### 1. 敏感目录保护

```bash
# 创建 .claudeignore 文件，排除敏感文件/目录
nano .claudeignore
```

```
# .claudeignore 内容示例
.env
.env.*
secrets/
*.pem
*.key
*.p12
node_modules/
.git/
```

### 2. 在 CLAUDE.md 中声明安全规则

```markdown
## 安全规则（Claude 必须遵守）

- 禁止读取 .env 文件内容
- 禁止执行 rm -rf 命令
- 禁止修改 .git 目录
- 任何数据库操作前必须先告诉我
- 禁止向外部发送任何 API 请求（除非我明确要求）
```

### 3. 重要操作前 Git 提交

```bash
# 让 Claude 做大改动前，先提交当前状态
git add .
git commit -m "checkpoint: before refactoring"

# 这样即使出问题也能回滚
git reset --hard HEAD
```

---

## ⚠️ 危险操作清单

以下操作要**特别谨慎**，在 Claude 执行前仔细检查：

```bash
# 🚨 危险！递归删除
rm -rf ./some-folder

# 🚨 危险！覆盖文件
> important-file.txt

# 🚨 危险！数据库操作
DROP TABLE users;
DELETE FROM users;

# 🚨 危险！系统级命令
sudo rm ...
chmod 777 ...

# ⚠️ 注意！修改配置文件
# package.json、.env、nginx.conf 等
```

---

## 🔑 API Key 安全

### 正确的做法

```bash
# 用环境变量，不要硬编码
export ANTHROPIC_API_KEY="sk-ant-..."

# 在代码中
const apiKey = process.env.ANTHROPIC_API_KEY;  // ✅ 正确
```

### 错误的做法

```javascript
// ❌ 绝对不要这样！
const apiKey = "sk-ant-api03-xxxxxxxxxxxxxxxx";
```

### 检查是否泄露

```bash
# 检查 .gitignore 是否包含 .env
cat .gitignore | grep ".env"

# 如果没有，立即添加
echo ".env" >> .gitignore
echo ".env.*" >> .gitignore
```

---

## 📊 权限配置场景参考

### 场景1：学习/实验（宽松）

```json
{
  "permissions": {
    "allow": ["Read", "Write", "Edit", "Bash"],
    "deny": []
  }
}
```

适合：学习阶段、测试项目，失误代价低

### 场景2：日常开发（平衡）

```json
{
  "permissions": {
    "allow": [
      "Read",
      "Write",
      "Edit",
      "Bash(npm *)",
      "Bash(git *)",
      "Bash(node *)"
    ],
    "deny": [
      "Bash(rm -rf *)",
      "Bash(sudo *)"
    ]
  }
}
```

适合：个人项目开发，有基本保护

### 场景3：生产环境（严格）

```json
{
  "permissions": {
    "allow": ["Read"],
    "deny": ["Write", "Edit", "Bash"]
  }
}
```

适合：分析代码、只读任务，绝对安全

---

## 📝 本节小结

1. 权限系统是安全网，防止 Claude 误操作
2. 三种配置方式：交互确认、配置文件、启动参数
3. 安全实践：`.claudeignore`、CLAUDE.md 安全规则、Git 做 checkpoint
4. 数据库操作、递归删除等高危操作要格外小心

---

## ✏️ 课后练习

1. 为你的 Todo 项目创建 `.claude/settings.json`，配置合理的权限
2. 创建 `.claudeignore` 文件，排除 `.env` 和其他敏感文件
3. 在 CLAUDE.md 中加入安全规则部分

---

## ➡️ 下一节

[第07节：文件操作实战 →](../07-文件操作实战/README.md)
