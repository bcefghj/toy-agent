# React + TypeScript 项目 Rules 模板

将以下内容复制到你的项目根目录的 `.cursorrules` 文件中：

```markdown
# React + TypeScript 项目规范

## 技术栈
- React 18 + TypeScript
- Tailwind CSS（样式）
- React Router v6（路由）
- Axios（HTTP 请求）
- Zustand 或 Context API（状态管理）

## TypeScript 规范
- 禁止使用 any 类型，用 unknown 替代不确定类型
- 所有 Props 必须定义 interface
- 优先使用 type，需要 extends 时用 interface
- 函数返回类型明确标注

## React 规范
- 使用函数组件 + Hooks，不用类组件
- 使用 <script setup> 等价于 React 的 函数组件 + Hooks
- 每个组件单独一个文件
- 文件名：组件用 PascalCase（Button.tsx），Hook 用 use 开头（useAuth.ts）
- 组件超过 200 行，考虑拆分

## 代码风格
- 使用 const，不用 let（除非需要重赋值）
- 使用箭头函数
- 异步操作用 async/await，不用 .then/.catch
- 错误用 try-catch 捕获

## 注释
- 复杂逻辑写中文注释
- 每个 Hook 和工具函数写 JSDoc（英文）
- 不写显而易见的注释

## 安全
- 不把 API key 写进代码
- 用户输入必须验证
- XSS 敏感场景用 DOMPurify

## 禁止事项
- 不用 console.log（用 logger 工具）
- 不在组件里直接修改 state（用 setState）
- 不跳过 TypeScript 类型检查（@ts-ignore 除非必要）
```
