# 第14节：前端项目实战

> 用 Claude Code 快速开发 React 前端，从设计到实现一气呵成

---

## 🎯 本节目标

- 用 Claude Code 搭建 React 项目
- 实现完整的前端 UI 组件
- 学会用 AI 做 UI/UX 优化

---

## 🎨 项目：个人记账应用前端

**功能**：账单记录、分类统计、图表展示、月度报告

---

## 第一步：项目搭建

```bash
# Claude Code 会帮你执行这些命令
claude

> 帮我创建一个记账应用的 React 前端项目：

【技术栈】
- React 18 + TypeScript
- Vite（构建工具）
- Tailwind CSS（样式）
- shadcn/ui（UI 组件库）
- Recharts（图表）
- Zustand（状态管理）
- React Hook Form（表单）

【初始化步骤】
1. 用 Vite 创建项目：npm create vite@latest budget-app -- --template react-ts
2. 安装所有依赖
3. 配置 Tailwind CSS
4. 初始化 shadcn/ui
5. 创建基础目录结构

【目录结构】
src/
├── components/
│   ├── ui/          # shadcn/ui 组件（自动生成）
│   ├── TransactionForm.tsx
│   ├── TransactionList.tsx
│   ├── CategoryChart.tsx
│   └── MonthlyReport.tsx
├── stores/
│   └── transactionStore.ts
├── types/
│   └── transaction.ts
└── App.tsx
```

---

## 第二步：核心组件开发

```bash
> 请实现 TransactionForm 组件：

【功能】
- 输入：金额、描述、类别（下拉选择）、日期
- 类别选项：餐饮、交通、购物、娱乐、医疗、其他
- 支持添加收入和支出（用 Tab 切换）
- 表单验证：金额必须大于 0，描述不能为空
- 提交后清空表单

【UI 要求】
- 使用 shadcn/ui 的 Card、Input、Select、Button 组件
- 支出用红色主题，收入用绿色主题
- 移动端友好（响应式设计）

【代码要求】
- TypeScript 类型完整
- 用 React Hook Form + Zod 做验证
- 组件要可复用，数据通过 props 传入和回调输出
```

---

## 第三步：图表和统计

```bash
> 请实现 CategoryChart 组件，显示各类别的支出占比：

【要求】
- 使用 Recharts 的饼图（PieChart）
- 显示每个类别的金额和百分比
- 点击图例可以隐藏/显示该类别
- 空数据时显示友好提示
- 颜色要好看，建议使用渐变

【数据格式】
interface CategoryData {
  category: string;
  amount: number;
  percentage: number;
  color: string;
}
```

---

## 第四步：AI 辅助 UI 优化

```bash
> 帮我优化整个应用的 UI：

1. 读取所有组件文件
2. 检查是否有以下问题：
   - 移动端适配（小屏幕显示是否正常）
   - 颜色对比度（是否满足无障碍标准）
   - 加载状态（有没有骨架屏或加载动画）
   - 空状态（没有数据时显示什么）
   - 错误状态（出错时显示什么）

3. 逐个修复发现的问题
4. 添加以下体验优化：
   - 添加交易时有成功的动画反馈
   - 删除时有确认对话框
   - 数字金额有千分位格式化（¥1,234.56）
```

---

## 🎯 关键技巧：用 AI 加速 UI 开发

### 让 Claude 写组件时，描述清楚 UI

```bash
# ❌ 太模糊
> 帮我写一个用户卡片

# ✅ 描述清楚
> 帮我写一个 UserCard 组件：
  - 左边是头像（圆形，40x40px，用 Next Image 组件）
  - 右边是用户信息：
    - 第一行：用户名（16px bold）
    - 第二行：邮箱（14px gray-500）
  - 右上角有一个"编辑"图标按钮
  - hover 时整张卡片背景变浅灰
  - 点击整张卡片触发 onClick 事件
  - 用 Tailwind CSS 实现
```

### 让 Claude 做 UI 审查

```bash
> 检查我所有的 React 组件，找出：
  1. 没有 key prop 的列表渲染
  2. 没有 alt 属性的图片
  3. 事件处理函数没有用 useCallback 包裹的（可能导致不必要重渲染）
  4. 在 useEffect 里直接操作 DOM 的（应该用 ref）
  5. 找出后直接修复
```

---

## 📱 响应式设计检查

```bash
> 检查应用的响应式设计，确保在以下断点都正常显示：
  - 手机（375px）
  - 平板（768px）  
  - 桌面（1280px）
  
  对每个断点，检查：
  - 文字是否溢出
  - 按钮是否可点击（最小 44x44px）
  - 表格/图表是否可滚动
  - 导航是否折叠为汉堡菜单
```

---

## 📝 本节小结

1. 用 Vite + React + TypeScript + Tailwind 快速启动项目
2. 描述 UI 要精确：尺寸、颜色、交互、状态
3. 让 Claude 做 UI 审查：可访问性、性能、状态处理
4. 响应式设计：移动端优先，再适配大屏

---

## ✏️ 课后练习

1. 完成整个记账应用前端（可以先用假数据）
2. 让 Claude 给应用添加"暗黑模式"
3. 用 Claude 给所有组件写 Storybook 故事

---

## ➡️ 下一节

[第15节：后端项目实战 →](../15-后端项目实战/README.md)
