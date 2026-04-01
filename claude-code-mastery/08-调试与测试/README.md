# 第08节：调试与测试

> 用 Claude Code 快速定位 Bug、自动写测试，让代码更可靠

---

## 🎯 本节目标

- 用 Claude Code 高效调试代码
- 让 Claude 自动编写测试
- 学习 TDD（测试驱动开发）工作流

---

## 🐛 用 Claude 调试 Bug

### 基础调试流程

```bash
# 1. 描述错误现象
> 运行 node index.js 报错了，错误信息是：
  TypeError: Cannot read properties of undefined (reading 'email')
  at getUserEmail (/src/utils/user.js:15:20)
  
  请帮我分析原因并修复

# 2. Claude 会读取相关文件，找出原因
# 3. Claude 会修改代码并解释原因
# 4. 你运行代码验证修复
```

### 让 Claude 重现 Bug

```bash
> 我的 processPayment 函数在以下情况会崩溃：
  - 用户余额为 0 时
  - 支付金额大于 1000 时
  - 并发请求时（可能是竞态条件）
  
  请帮我：
  1. 读取 src/services/payment.js
  2. 分析这三种情况下代码的行为
  3. 找出问题所在
  4. 修复所有三个问题
  5. 写测试用例验证修复
```

### 调试神技：添加详细日志

```bash
> 我的程序在处理大文件时会卡住，但我不知道卡在哪里。
  
  请帮我在关键位置添加性能计时日志：
  - 使用 console.time() / console.timeEnd()
  - 在每个主要步骤前后打印时间
  - 添加内存使用情况监控
  
  之后我运行程序，用日志输出来定位瓶颈
```

---

## ✅ 自动编写测试

### 为已有代码写测试

```bash
> 请为 src/utils/validation.js 编写完整的单元测试：

  1. 读取这个文件，了解所有函数的功能
  2. 使用 Jest 框架
  3. 每个函数至少写以下测试：
     - 正常情况（happy path）
     - 边界值（空字符串、null、undefined）
     - 错误情况（无效输入）
  4. 测试文件保存为 src/utils/validation.test.js
  5. 运行 npm test 确认所有测试通过
```

### 测试驱动开发（TDD）

TDD 的核心理念：**先写测试，再写代码**

```bash
# TDD 工作流

# 第一步：写测试（还没有实现）
> 我想实现一个 parseCSV 函数，请先为它写测试用例：
  
  功能描述：
  - 输入：CSV 格式的字符串
  - 输出：JavaScript 数组（每行是一个对象）
  - 支持：有标题行、引号内包含逗号、空值
  
  请写测试用例但不要实现函数，让测试先失败

# 第二步：实现代码（让测试通过）
> 现在请实现 parseCSV 函数，让所有测试通过。
  不要修改测试文件！
  实现完成后运行测试确认全部通过。

# 第三步：重构（保持测试通过）
> 现在优化 parseCSV 的实现，让它更高效。
  重构过程中测试必须始终保持通过。
```

---

## 🧪 不同类型的测试

### 单元测试

```bash
> 为 calculateDiscount 函数写单元测试：
  - 这是纯函数，不涉及数据库或网络
  - 使用 Jest
  - 覆盖率要达到 100%
```

### 集成测试

```bash
> 为 /api/users 接口写集成测试：
  - 使用 Supertest
  - 需要模拟（mock）数据库操作
  - 测试 GET、POST、PUT、DELETE 四种请求
  - 验证响应状态码和返回数据格式
```

### Mock 模拟

```bash
> 我的 emailService.js 会真正发邮件，在测试时不能真发。
  请帮我创建一个 mock 版本：
  1. 用 jest.mock() 模拟 nodemailer
  2. 记录"发送"了哪些邮件
  3. 提供方法查询是否发送了特定邮件
```

---

## 🔄 CI 测试工作流

让 Claude 帮你建立自动化测试流程：

```bash
> 请帮我配置一个 GitHub Actions 工作流，实现：
  1. 每次 push 到 main 分支时自动运行测试
  2. 每次创建 PR 时也运行测试
  3. 测试失败时阻止合并
  4. 输出测试覆盖率报告
  
  项目使用 Node.js 22 + Jest
```

---

## 💡 调试技巧汇总

### 技巧1：提供完整的错误信息

```bash
# ❌ 信息太少
> 我的代码报错了，帮我修

# ✅ 完整信息
> 运行 npm run build 时报错：

错误信息：
SyntaxError: Unexpected token 'export'
    at wrapSafe (internal/modules/cjs/loader.js:915:16)
    at Module._compile (internal/modules/cjs/loader.js:963:27)

相关文件是 src/utils/helper.js

请分析原因并修复
```

### 技巧2：让 Claude 解释修复原因

```bash
> 修复完成后，请用简单的语言解释：
  1. 为什么会出现这个 Bug
  2. 你是怎么修复的
  3. 下次怎么避免同样的问题
```

### 技巧3：让 Claude 帮你写调试工具

```bash
> 帮我写一个调试辅助脚本 debug-helper.js：
  - 可以打印对象的深层结构（比 console.log 好看）
  - 可以追踪函数调用链
  - 可以测量代码执行时间
```

---

## 🎮 实战：修复真实 Bug

这是一个有 Bug 的代码，让我们用 Claude 修复它：

```javascript
// buggy-code.js（有意埋了5个 Bug）
function processUsers(users) {
  let results = [];
  
  for (let i = 0; i <= users.length; i++) {  // Bug 1: <= 应该是 <
    const user = users[i];
    
    if (user.age > 18) {
      results.push({
        name: user.Name,  // Bug 2: 大小写错误，应该是 user.name
        isAdult: true,
        email: user.email.toLowerCase()  // Bug 3: email 可能是 undefined
      });
    }
  }
  
  // Bug 4: 没有返回结果
}

// Bug 5: 函数名拼错了
function caluclateTax(income) {
  return income * 0.2;
}
```

```bash
# 把这段代码保存为 buggy-code.js，然后
> 请读取 buggy-code.js，找出所有的 Bug 并修复它们。
  修复后为这些函数写单元测试。
```

---

## 📝 本节小结

1. **调试**：提供完整错误信息，让 Claude 定位 → 修复 → 解释
2. **测试编写**：让 Claude 读代码，自动生成覆盖所有情况的测试
3. **TDD 工作流**：先写测试 → 再实现 → 再重构
4. **Mock**：用 `jest.mock()` 隔离外部依赖，让测试更可靠

---

## ✏️ 课后练习

1. 找一个开源项目中的 Issue，让 Claude 帮你分析原因并提出修复方案
2. 为你的 Todo 应用写完整的测试，目标：覆盖率 80%+
3. 在你的 Todo 应用里故意埋 3 个 Bug，截图保存，然后让 Claude 找出来

---

## ➡️ 下一节

[第09节：MCP 扩展工具 →](../09-MCP扩展工具/README.md)
