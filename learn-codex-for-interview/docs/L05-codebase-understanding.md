# L05 — 读懂整个项目：Codex 如何理解你的代码库

> **核心口号**：*"Codex 不只看你给它的代码，它看整个项目——这是它比 ChatGPT 强大的核心原因。"*

---

## 本课目标

- 理解 Codex 如何读取和理解整个代码库
- 掌握 200k token 上下文窗口的用法
- 学会帮助 Codex 更好地理解你的项目
- 理解上下文管理的重要性（影响输出质量）

---

## 1. Codex vs 传统 AI 的核心差异

```
传统方式（ChatGPT/Copilot）：
  你粘贴一段代码 → AI 只看那段代码 → 给建议
  问题：AI 不知道这段代码的"上下文"——
         它不知道你用什么框架、有什么约定、
         其他模块是怎么写的

Codex CLI 的方式：
  Codex 主动读取整个项目 → 理解全局 → 给出符合项目风格的代码
  优势：生成的代码符合已有的架构和约定
```

**举例**：

```python
# 你问"写一个用户查询函数"

# ChatGPT 可能给你：
def get_user(user_id):
    return db.query(f"SELECT * FROM users WHERE id={user_id}")  # SQL 注入风险

# Codex CLI 读了你的项目后，知道你用 SQLAlchemy：
def get_user(user_id: int) -> Optional[User]:
    return db.session.query(User).filter(User.id == user_id).first()
    # 符合你项目的风格、框架、类型注解约定
```

---

## 2. Codex 如何读取项目（工作原理）

```
Codex 启动时的流程：

1. 扫描目录结构
   └── 得到项目的整体架构图

2. 读取关键文件
   ├── AGENTS.md（项目 AI 指令）
   ├── README.md（项目说明）
   ├── package.json / requirements.txt（依赖）
   ├── .env.example（环境变量结构）
   └── 入口文件（main.py、index.js 等）

3. 按需读取相关文件
   └── 当你说"修改用户登录功能"时，
       Codex 会找到 auth/ 相关的所有文件

4. 构建上下文
   └── 把相关信息打包成 API 请求发送给模型
```

---

## 3. 200k Token 上下文窗口

这是面试高频考点！

```
什么是 Token？
  Token ≈ 一个单词或一个汉字
  200k token ≈ 约 15 万个英文单词 ≈ 约 100 万个汉字

200k Token 能装多少代码？
  ├── 小型项目（<1万行代码）：可以装下整个项目
  ├── 中型项目（1-5万行）：装下核心模块
  └── 大型项目（>10万行）：装下相关模块

Codex 的策略：
  不是把所有代码塞进去，而是"智能选择相关的部分"
```

**上下文优先级**（Codex 会优先读取）：
```
1️⃣  AGENTS.md（最高优先级，项目指令）
2️⃣  当前任务涉及的文件
3️⃣  被引用/导入的相关文件
4️⃣  测试文件（理解预期行为）
5️⃣  README 和配置文件
6️⃣  其他文件（如果还有空间）
```

---

## 4. 帮助 Codex 更好地理解项目

### 方法一：AGENTS.md（最重要）

这是告诉 Codex "你需要知道的项目信息"的最佳方式：

```markdown
# AGENTS.md 示例

## 项目概述
这是一个电商平台后端，使用 Python FastAPI + PostgreSQL。

## 目录结构
- src/models/：数据库模型（SQLAlchemy）
- src/routers/：API 路由处理器
- src/services/：业务逻辑层
- src/utils/：工具函数
- tests/：所有测试文件

## 技术约定
- 所有 API 函数都有类型注解
- 错误处理统一使用 src/utils/exceptions.py 里的自定义异常
- 数据库操作通过 Repository Pattern（见 src/repositories/）
- 新功能必须有对应的单元测试

## 命名规范
- 文件名：snake_case（user_service.py）
- 类名：PascalCase（UserService）
- 函数名：snake_case（get_user_by_id）

## 禁止事项
- 不要直接写裸 SQL，使用 SQLAlchemy ORM
- 不要修改 .env 文件，只能修改 .env.example
- 数据库字段不能删除，只能废弃标记（保持向后兼容）
```

### 方法二：清晰的目录结构

```
好的目录结构帮助 Codex 快速定位：

✅ 清晰结构：
ecommerce/
├── src/
│   ├── models/
│   │   ├── user.py
│   │   └── product.py
│   ├── routers/
│   │   ├── auth.py
│   │   └── products.py
│   └── services/
│       └── user_service.py
├── tests/
└── AGENTS.md

❌ 混乱结构（Codex 也会迷路）：
project/
├── file1.py
├── stuff.py
├── misc/
│   └── things.py
└── new2_final_v3.py
```

### 方法三：良好的代码注释（关键处）

```python
# Codex 看到这个注释，能更好理解这段代码的意图
# Business Rule: 用户只能查看自己的订单，管理员可以查看所有订单
def get_orders(user_id: int, is_admin: bool = False) -> List[Order]:
    if is_admin:
        return db.query(Order).all()
    return db.query(Order).filter(Order.user_id == user_id).all()
```

---

## 5. 大型项目的上下文策略

当项目很大，Codex 不能一次性读取所有文件时：

**策略一：明确指定文件**
```bash
# 不要说
"修改用户功能"

# 要说
"修改 src/routers/users.py 里的用户查询接口，
 参考 src/routers/products.py 的实现风格"
```

**策略二：分模块工作**
```bash
# 按模块给 Codex 任务，而不是跨模块的大任务

✅ "帮我重构 auth 模块的所有代码"（范围明确）
❌ "帮我优化整个项目的性能"（太大，上下文不够）
```

**策略三：利用 /export 保存上下文**
```bash
# 在 Codex 内
/export session.json

# 下次继续时
/load session.json
# Codex 重新了解上次的上下文
```

---

## 6. 上下文对质量的影响

```
上下文质量 → 输出质量

低质量上下文（混乱项目 + 没有 AGENTS.md）：
  Codex 生成的代码可能：
  ├── 不符合项目风格
  ├── 命名和已有代码不一致
  └── 重复实现已有的功能

高质量上下文（清晰结构 + 完善 AGENTS.md）：
  Codex 生成的代码：
  ├── 符合项目的架构模式
  ├── 复用已有的工具函数
  ├── 遵循命名约定
  └── 自动写符合项目规范的测试
```

---

## 动手练习

**练习 1**：观察 Codex 的文件读取
```
在一个有多个文件的项目里运行 Codex，
让它完成一个跨文件的任务（比如"给所有 API 接口加日志"）。
观察 Codex 读取了哪些文件，是否理解了项目结构。
```

**练习 2**：创建你的第一个 AGENTS.md
```
为你现有的一个项目创建 AGENTS.md，包含：
- 项目概述
- 目录结构说明
- 技术约定
- 禁止事项

然后比较有无 AGENTS.md 时 Codex 输出的质量差异。
```

---

## 面试题

1. **Codex 是如何理解整个代码库的？与 ChatGPT 的区别是什么？**
   > Codex CLI 主动扫描目录结构，按需读取相关文件（优先读 AGENTS.md、入口文件、相关模块），在 200k token 上下文窗口内构建项目理解。ChatGPT 只能看你手动粘贴的片段，无法获取项目上下文。

2. **什么是 Token？200k token 大概能装多少代码？**
   > Token 大约等于一个英文单词或一个汉字。200k token ≈ 15 万英文单词，可以装下一个中小型项目的核心代码。Codex 会智能选择相关部分，而不是盲目地把所有代码塞进上下文。

3. **如何帮助 Codex 更好地理解你的项目？**
   > 三个关键手段：① 编写 AGENTS.md（项目指令文件）② 保持清晰的目录结构 ③ 在关键业务逻辑处添加注释说明意图。

4. **当项目很大，上下文装不下所有代码时，Codex 怎么处理？你应该如何应对？**
   > Codex 会智能截取最相关的代码。你应该：明确指定相关文件、按模块分割任务、用 /export 保存和恢复会话上下文。

---

## 本课小结

```
✅ Codex 主动读整个项目，不只看你粘贴的代码
✅ 上下文优先级：AGENTS.md > 相关文件 > 测试 > 其他
✅ 200k token ≈ 可装下一个中小型项目
✅ AGENTS.md 是提升 Codex 输出质量的最重要手段
✅ 大项目：明确指定文件、按模块工作
✅ 代码质量（结构清晰、注释合理）直接影响 Codex 输出质量
```

---

➡️ 下一课：[L06 — AGENTS.md：给 Codex 写"工作说明书"](./L06-agents-md.md)
