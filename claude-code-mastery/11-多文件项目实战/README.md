# 第11节：多文件项目实战

> 用 Claude Code 驾驭大型多文件项目，理解上下文管理技巧

---

## 🎯 本节目标

- 让 Claude 快速理解大型项目结构
- 学会跨文件重构技巧
- 掌握上下文管理，避免 token 超限

---

## 🗂️ 大型项目的挑战

当项目有几十个文件时：
- Claude 的上下文窗口是有限的（无法同时读所有文件）
- 改一个文件可能影响很多其他文件
- 需要有策略地管理信息

---

## 🧭 策略1：让 Claude 先绘制地图

```bash
> 请帮我快速了解这个项目，不要读所有文件，只要：
  1. 读取 package.json 了解技术栈
  2. 查看顶层目录结构
  3. 读取入口文件（index.js / main.ts / app.js）
  4. 读取每个主要目录的 index 文件（如果有的话）
  5. 给我一个"项目地图"——用树状图展示各模块的职责
```

---

## 🔗 策略2：跨文件修改的正确方式

```bash
# 错误方式：一次改太多
> 重构整个项目

# 正确方式：分步骤，每步验证
> 第一步：只修改 src/models/User.ts，
  将 User 类改成 TypeScript interface，
  保持所有字段不变，完成后运行测试

> 第二步：查看哪些文件 import 了 User，
  列出来让我看看有多少个

> 第三步：逐个修改这些文件，适配新的 User interface
```

---

## 📦 实战项目：电商系统架构

```bash
mkdir ecommerce-demo
cd ecommerce-demo
claude

> 请帮我创建一个简单电商系统的项目骨架：

【目录结构】
ecommerce/
├── src/
│   ├── models/         # 数据模型
│   │   ├── User.ts
│   │   ├── Product.ts
│   │   └── Order.ts
│   ├── services/       # 业务逻辑
│   │   ├── UserService.ts
│   │   ├── ProductService.ts
│   │   └── OrderService.ts
│   ├── controllers/    # HTTP 控制器
│   │   ├── userController.ts
│   │   ├── productController.ts
│   │   └── orderController.ts
│   ├── routes/         # 路由配置
│   │   └── index.ts
│   └── app.ts         # Express 应用入口
├── tests/
│   └── services/
└── package.json

【要求】
- TypeScript
- Express.js
- 每个 model 定义接口和类型
- service 层负责业务逻辑
- controller 只负责 HTTP 请求/响应
- 模块间通过依赖注入解耦
```

---

## 🔄 上下文管理技巧

### 当对话太长时

```bash
# 方法1：压缩历史
/compact

# 方法2：开新会话，但先总结
> 请总结一下我们这个会话做了什么，
  列出所有已完成的修改和尚未完成的任务，
  我要用这个来开启新的会话继续工作
```

### 新会话继续工作

```bash
# 新会话开始时
> 我们正在重构 ecommerce 项目（在 ~/projects/ecommerce）。
  上个会话的进度：
  - ✅ 已完成：User、Product 模型迁移到 TypeScript
  - ✅ 已完成：UserService 重写
  - ❌ 未完成：OrderService 和 OrderController
  
  请继续上次的工作，从 OrderService 开始
```

---

## 📝 本节小结

1. **先绘地图**：了解项目结构，再动手修改
2. **分步执行**：每步改完就验证，不要一次改太多
3. **上下文管理**：用 `/compact` 压缩，或新会话时给出进度摘要
4. **依赖追踪**：改完核心文件后，让 Claude 找出所有受影响的文件

---

## ✏️ 课后练习

1. 找一个 GitHub 上有 20+ 个文件的项目，让 Claude 给你画出"项目地图"
2. 在电商项目中，添加一个新功能"优惠券"，让 Claude 规划需要修改哪些文件
3. 练习分步重构：把电商项目的回调式代码改成 async/await，每次只改一个文件

---

## ➡️ 下一节

[第12节：代码重构实战 →](../12-代码重构实战/README.md)
