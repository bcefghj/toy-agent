# 第07节：文件操作实战

> 掌握用 Claude Code 高效读写文件、批量处理、代码生成的技巧

---

## 🎯 本节目标

- 让 Claude 智能读取和分析代码文件
- 批量修改多个文件
- 代码生成最佳实践

---

## 📁 文件操作基础

### 读取文件

```bash
# 直接告诉 Claude 你想分析什么
> 读取 src/utils/auth.js 文件，告诉我这个模块做了什么

> 读取项目里所有的 .test.js 文件，统计测试覆盖了哪些功能

> 找到项目中所有包含 TODO 注释的文件，列出来
```

### 创建文件

```bash
> 在 src/components/ 目录下创建一个 Button 组件，
  使用 React + TypeScript，
  支持 variant（primary/secondary/danger）和 size（sm/md/lg）属性，
  用 Tailwind CSS 写样式
```

### 修改文件

```bash
> 打开 src/api/users.js，把所有的 callback 风格改成 async/await 风格，
  保持功能不变，确保修改前后通过同样的测试
```

---

## 🔥 实战：批量文件操作

### 案例1：统一项目中的错误处理

**场景**：项目里的 10 个 API 路由文件，错误处理方式不统一。

```bash
> 请帮我做以下批量修改：

1. 找到 src/routes/ 目录下所有的 .js 文件
2. 检查每个文件的错误处理方式
3. 统一改成以下格式：
   try {
     const result = await someOperation();
     res.json({ success: true, data: result });
   } catch (error) {
     console.error('操作失败:', error);
     res.status(500).json({ success: false, message: error.message });
   }
4. 修改后运行 npm test 确认没有破坏功能
```

### 案例2：给老项目添加 TypeScript 类型

```bash
> 我有一个 JavaScript 项目，想逐步迁移到 TypeScript。
  
  请先帮我处理 src/models/user.js：
  1. 读取这个文件，分析所有的函数签名和数据结构
  2. 创建对应的 TypeScript 类型文件 src/types/user.ts
  3. 把 user.js 改名为 user.ts
  4. 添加完整的 TypeScript 类型注解
  5. 确保 tsconfig.json 配置正确
```

### 案例3：批量重命名变量

```bash
> 我们决定把项目里的 "userId" 统一改成 "user_id"（下划线风格）。

  请帮我：
  1. 找到所有出现 "userId" 的文件（排除 node_modules 和测试文件）
  2. 列出受影响的文件和行号让我确认
  3. 确认后，批量替换，注意：
     - 变量名替换：userId → user_id
     - API 返回的 JSON key 也要替换
     - 数据库字段名不要改（数据库用下划线已经正确了）
```

---

## 🧠 让 Claude 理解复杂代码

### 快速理解陌生项目

```bash
# 接手了一个没有文档的老项目
> 请帮我分析这个项目的整体架构：
  1. 从 package.json 了解依赖和技术栈
  2. 读取入口文件（通常是 index.js 或 app.js）
  3. 分析主要的目录结构
  4. 用流程图（文字版）说明数据是如何流动的
  5. 指出这个项目的主要模块和它们的职责
```

### 找代码中的问题

```bash
> 读取 src/services/payment.js，帮我：
  1. 找出所有潜在的 Bug
  2. 找出安全漏洞（特别是用户输入处理）
  3. 找出性能问题
  4. 列出改进建议，按优先级排序（P1/P2/P3）
```

---

## 📊 文件组织最佳实践

### 让 Claude 帮你整理文件结构

```bash
> 我的项目文件结构有点乱，请帮我：
  1. 扫描当前的文件结构
  2. 根据 MVC 模式提出重组建议
  3. 生成迁移计划（具体步骤，不要直接执行）
  4. 等我确认后再执行
```

### 生成文件索引

```bash
> 请扫描 src/ 目录下的所有文件，生成一个 FILE_STRUCTURE.md，
  包括：
  - 每个文件的路径
  - 文件的主要功能（一句话）
  - 文件导出了哪些主要函数/组件
```

---

## 💡 高效文件操作技巧

### 技巧1：先让 Claude 列出计划再执行

```bash
# ❌ 直接让 Claude 改
> 把所有文件里的 console.log 删掉

# ✅ 先列计划，再执行
> 帮我找出所有包含 console.log 的文件，
  列出文件名和行数，让我决定哪些要删、哪些要保留。
  等我确认后再执行删除。
```

### 技巧2：指定文件范围

```bash
# 明确指定范围，避免误改
> 只修改 src/components/ 目录下的文件，不要碰其他目录

> 排除 node_modules/、.git/、build/ 目录
```

### 技巧3：修改前让 Claude 解释

```bash
> 在修改 database.js 之前，先把你要做的所有改动列出来，
  我确认后再执行
```

---

## 🎮 实战练习项目

创建一个"日志分析工具"：

```bash
mkdir log-analyzer
cd log-analyzer
claude

> 请帮我创建一个日志分析工具，要求：

【项目结构】
log-analyzer/
├── src/
│   ├── parser.js     # 解析日志文件
│   ├── analyzer.js   # 分析统计
│   └── reporter.js   # 生成报告
├── samples/
│   └── app.log       # 示例日志文件（需要生成）
└── index.js          # 入口

【功能要求】
1. 读取指定的日志文件
2. 统计不同级别的日志数量（ERROR/WARN/INFO/DEBUG）
3. 找出出现最多的错误类型
4. 生成统计报告（控制台输出和 report.txt 文件）

【日志格式示例】
[2026-03-01 10:23:45] ERROR: Database connection failed
[2026-03-01 10:23:46] WARN: Retry attempt 1/3
[2026-03-01 10:23:47] INFO: Server started on port 3000

请先创建示例日志文件（100行随机日志），再实现解析功能
```

---

## 📝 本节小结

1. **读取文件**：直接描述你想分析什么，Claude 会找到对应文件
2. **批量修改**：先让 Claude 列出计划，确认后再执行
3. **代码理解**：Claude 能读懂复杂项目架构，生成文档
4. **安全原则**：大改动前先 git commit，出错可以回滚

---

## ✏️ 课后练习

1. 接手一个开源项目，让 Claude 帮你分析它的架构（推荐：express、koa 等小型项目）
2. 创建 10 个格式不统一的 JS 文件，让 Claude 批量格式化它们
3. 让 Claude 扫描一个项目，找出所有没有错误处理的 async 函数

---

## ➡️ 下一节

[第08节：调试与测试 →](../08-调试与测试/README.md)
