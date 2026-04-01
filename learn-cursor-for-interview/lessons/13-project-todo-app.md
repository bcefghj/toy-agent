# 第 13 课：实战项目 1——用 Cursor 做一个 Todo App

> **学习目标：** 用 Cursor 从零开始做一个完整的 Todo App，整合前几课学到的所有技能

---

## 🎯 项目目标

**做什么：** 一个功能完整的 Todo List 网页应用

**最终效果：**
- 添加待办事项
- 标记任务完成/未完成
- 删除任务
- 按状态筛选（全部/待完成/已完成）
- 数据持久化（刷新后不消失）
- 好看的界面

**技术栈：** HTML + CSS + JavaScript（不用框架，适合零基础）

---

## 📋 开发流程（按课程所学）

### Phase 1：Plan 模式规划

首先用 **Plan 模式** 规划整个项目：

在 Composer（Cmd+I）里切换到 Plan 模式，输入：

```
我要创建一个 Todo List 网页应用，功能：
- 添加任务（输入框 + 按钮，支持回车键）
- 标记完成（点击任务前面的圆圈）
- 删除任务（每条任务右边有删除按钮）
- 筛选：全部 / 待完成 / 已完成
- 统计：显示"还有 X 项未完成"
- localStorage 数据持久化
- 响应式设计，手机端也能用

技术：原生 HTML + CSS + JavaScript（不用任何框架）
设计风格：现代简洁，深色主题

请给我详细的实现计划
```

### Phase 2：创建项目结构

确认计划后，让 Composer 创建基础结构：

```
按照计划，创建项目文件结构：
- index.html（主页面）
- style.css（样式）
- app.js（JavaScript 逻辑）
```

### Phase 3：逐步开发

---

## 🏗️ Step 1：HTML 结构

用 Composer 生成 HTML：

```
帮我创建 index.html，包括：
- 漂亮的标题（Todo List + 今天日期）
- 输入区域（文本框 + 添加按钮）
- 筛选标签（全部/待完成/已完成）
- 任务列表容器
- 底部统计信息

语义化 HTML，添加适当的 class 名，方便 CSS 样式
```

**期望生成的代码类似：**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Todo List</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="app-container">
        <header class="app-header">
            <h1>✅ Todo List</h1>
            <p class="date" id="currentDate"></p>
        </header>
        
        <div class="input-section">
            <input type="text" id="todoInput" placeholder="添加新任务..." />
            <button id="addBtn">添加</button>
        </div>
        
        <div class="filter-section">
            <button class="filter-btn active" data-filter="all">全部</button>
            <button class="filter-btn" data-filter="active">待完成</button>
            <button class="filter-btn" data-filter="completed">已完成</button>
        </div>
        
        <ul class="todo-list" id="todoList"></ul>
        
        <footer class="app-footer">
            <span id="itemCount">0 项未完成</span>
            <button id="clearCompleted">清除已完成</button>
        </footer>
    </div>
    <script src="app.js"></script>
</body>
</html>
```

---

## 🎨 Step 2：CSS 样式

用 Composer 生成样式：

```
为 index.html 创建 style.css，要求：
- 深色主题（背景 #1a1a2e，卡片 #16213e）
- 卡片式布局，居中显示，最大宽度 600px
- 输入框有圆角，focus 时有蓝色发光效果
- 任务完成时文字有删除线效果
- 悬浮按钮有过渡动画
- 响应式：手机端正常显示
- 整体风格：现代、简洁、优雅
```

---

## ⚙️ Step 3：JavaScript 逻辑

这是最重要的部分，用 Cursor 帮你写逻辑：

```
创建 app.js，实现以下功能：

1. 数据结构：todos 数组，每项 {id, text, completed, createdAt}
2. localStorage 持久化：每次修改后自动保存，页面加载时读取
3. 渲染函数：根据当前筛选状态，渲染任务列表
4. 添加任务：从输入框获取文字，创建新任务对象，清空输入框
5. 切换完成状态：点击任务前的圆圈，切换 completed 属性
6. 删除任务：点击删除按钮，从数组中移除
7. 筛选：all（全部）/ active（未完成）/ completed（已完成）
8. 统计：显示未完成任务数量
9. 支持回车键添加任务
10. 显示当前日期

每个函数要有注释解释它做什么
```

---

## 🔧 Step 4：调试和完善

运行项目，发现问题，用 Cmd+K 修复：

```bash
# 在终端里开启本地服务器
npx live-server
# 或者直接双击打开 index.html
```

**常见问题和修复方法：**

| 问题 | 用 Cmd+K 的指令 |
|------|----------------|
| 回车键没反应 | "添加 keydown 事件监听，Enter 键触发添加" |
| 筛选不生效 | "检查 filter 逻辑，修复筛选功能" |
| 刷新后数据消失 | "检查 localStorage 的读写逻辑" |
| 手机上显示错位 | "检查响应式 CSS，修复移动端布局" |

---

## ✨ Step 5：功能增强

基础功能做完后，用 Composer 添加高级功能：

### 功能 A：拖拽排序
```
使用 HTML5 的 Drag and Drop API，让任务可以拖拽排序
不用任何外部库
```

### 功能 B：任务优先级
```
给每个任务添加优先级（高/中/低）
用不同颜色的圆点表示：高=红色，中=橙色，低=蓝色
添加任务时可以选择优先级
```

### 功能 C：截止日期
```
给任务添加可选的截止日期
如果今天是截止日，显示提醒样式（橙色边框）
如果过期未完成，显示红色警告
```

---

## 📁 最终项目结构

```
todo-app/
├── index.html      ← 主页面
├── style.css       ← 样式（约 150 行）
├── app.js          ← 逻辑（约 200 行）
├── .cursorrules    ← Cursor 规则文件
└── README.md       ← 项目说明
```

---

## 📝 写 README.md（简历用）

项目完成后，让 AI 帮你写 README：

```
帮我写这个 Todo App 项目的 README.md，包括：
- 项目描述（一句话）
- 功能特性列表（用 emoji 美化）
- 技术栈
- 本地运行方法
- 项目截图说明（用文字描述截图应该放哪）
- 可以写进简历的项目亮点

格式要专业，适合放在 GitHub 上
```

---

## 🏆 项目完成后的成果

你将获得：
- ✅ 一个功能完整的 Web 项目
- ✅ 理解了 HTML/CSS/JS 的配合方式
- ✅ 实践了 Cursor 的全部核心功能
- ✅ 一个可以放在 GitHub 上的作品

---

## ✅ 本课检查清单

- [ ] 用 Plan 模式规划了项目
- [ ] 用 Composer 生成了 HTML/CSS/JS
- [ ] 项目能在浏览器里正常运行
- [ ] 实现了所有基础功能
- [ ] 写了 README.md
- [ ] 代码上传到了 GitHub

---

## ➡️ 下一课

[第 14 课：实战项目 2——用 Cursor 做个人简历网站](14-project-portfolio.md)
