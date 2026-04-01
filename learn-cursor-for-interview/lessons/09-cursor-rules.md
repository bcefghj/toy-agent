# 第 09 课：Cursor Rules——教会 AI 你的规则

> **学习目标：** 学会创建和使用 Cursor Rules，让 AI 始终按你的项目规范来写代码

---

## 🤔 为什么需要 Rules？

你有没有遇到这种情况：
- 让 AI 写代码，它用了 `var`，但你们项目要求用 `const`
- AI 写的注释是英文，你想要中文
- AI 每次都要解释规则，太麻烦了

**Cursor Rules 解决了这个问题：写一次规则，AI 永远记住！**

---

## 📋 什么是 Cursor Rules？

Cursor Rules 是一个文本文件，里面写了给 AI 的**系统级指令**：
- 项目用什么技术栈
- 代码风格规范
- 命名规则
- 哪些模式要避免
- 任何你希望 AI 遵守的规则

AI 在每次帮你写代码前，都会先"读"这些规则。

---

## 🗂️ Rules 的三个级别

| 级别 | 位置 | 作用范围 |
|------|------|---------|
| **全局规则** | Cursor 设置 → Rules | 所有项目 |
| **项目规则** | 项目根目录 `.cursorrules` | 当前项目 |
| **目录规则** | `.cursor/rules/` 文件夹 | 特定文件夹 |

---

## 📝 如何创建项目规则（最常用）

### 方法 1：创建 .cursorrules 文件

在项目根目录创建 `.cursorrules` 文件：

```
my-project/
├── .cursorrules    ← 创建这个文件
├── src/
├── package.json
└── ...
```

### 方法 2：通过 Cursor 设置创建

1. 按 `Cmd + Shift + P`
2. 搜索 "Cursor Rules"
3. 按照提示创建

---

## 💡 一个完整的 .cursorrules 示例

```markdown
# 项目规范

## 技术栈
- 前端：React 18 + TypeScript + Tailwind CSS
- 后端：Node.js + Express + Prisma
- 数据库：PostgreSQL

## 代码风格
- 使用 const 和 let，禁止使用 var
- 使用箭头函数，避免使用 function 关键字
- 所有异步函数使用 async/await，不用 .then/.catch
- 文件命名：组件用 PascalCase（Button.tsx），工具函数用 camelCase（formatDate.ts）
- 变量和函数用英文命名

## React 规范
- 每个组件单独一个文件
- 使用函数组件，不用类组件
- Props 必须有 TypeScript 类型定义
- 使用 React hooks，不用类的生命周期方法

## 注释规范
- 复杂逻辑必须写中文注释
- 每个函数写 JSDoc 注释（英文）
- 不要写显而易见的注释

## 安全规范
- 所有用户输入必须验证
- 数据库查询使用 Prisma，不拼接 SQL 字符串
- 密码用 bcrypt 加密，不明文存储

## 禁止事项
- 不使用 any 类型（TypeScript）
- 不在 console.log 里输出敏感信息
- 不把 API key 写进代码文件
```

---

## 🎯 不同项目的 Rules 模板

### Python 项目模板

```markdown
# Python 项目规范

## 环境
- Python 3.11+
- 包管理：pip + requirements.txt

## 代码风格
- 遵循 PEP 8 规范
- 使用类型注解（Type Hints）
- 函数名和变量名用 snake_case
- 类名用 PascalCase

## 结构
- 每个函数只做一件事（单一职责）
- 错误处理用 try/except，明确指定异常类型
- 不用裸 except（不写 except:）

## 测试
- 所有新功能都写 pytest 测试
- 测试文件放在 tests/ 目录
- 测试函数以 test_ 开头
```

### Vue.js 项目模板

```markdown
# Vue.js 项目规范

## 技术栈
- Vue 3 + Composition API
- TypeScript
- Pinia（状态管理）
- Vue Router

## 组件规范
- 使用 <script setup> 语法
- Props 必须定义类型和默认值
- 组件名用 PascalCase
- 不超过 300 行代码，超了就拆分

## 样式
- 使用 scoped CSS
- CSS 类名用 BEM 命名法
```

---

## 🔧 创建目录级别的 Rules

对于大型项目，可以给不同目录设置不同规则：

```
.cursor/
├── rules/
│   ├── frontend.md    ← 只对 src/frontend/ 生效
│   ├── backend.md     ← 只对 src/backend/ 生效
│   └── tests.md       ← 只对 tests/ 生效
```

在每个规则文件的开头，指定适用的文件：

```markdown
---
globs: src/frontend/**/*.tsx, src/frontend/**/*.ts
---

# 前端规则
这里的规则只对 React 组件文件生效...
```

---

## 📈 有了 Rules 的效果

**没有 Rules：**
```
你每次都要说："用 TypeScript、用 async/await、
                 遵循我们的命名规范..."
```

**有了 Rules：**
```
直接说："帮我写一个用户登录 API"
AI 自动按规范写，不用重复说明！
```

---

## ✅ 本课检查清单

- [ ] 理解 Cursor Rules 是什么，为什么要用
- [ ] 能创建 `.cursorrules` 文件
- [ ] 写了一个适合自己项目的基础 Rules
- [ ] 测试过 AI 是否遵守了 Rules

---

## 🎯 课后作业

1. 在课后作业的计算器项目根目录，创建一个 `.cursorrules` 文件
2. 写入规则：所有函数必须有注释、变量名用英文、不用 var
3. 让 AI 重新修改一个函数，观察它是否遵守了规则

**思考题：** 如果你要做一个团队项目，Rules 文件应该放在哪里？应该提交到 git 里吗？

---

## ➡️ 下一课

[第 10 课：@引用技巧——精准告诉 AI 看哪里](10-context-references.md)
