# Use Computer：让 Claude 操控你的 Mac

> Claude Code 的桌面自动化功能，可以像人一样控制鼠标、键盘和屏幕。

---

## 什么是 Use Computer？

Use Computer 是 Claude 的**计算机使用工具（Computer Use Tool）**，让 AI 能够：

- 📸 **截屏**：实时获取屏幕内容
- 🖱️ **鼠标控制**：移动、点击、拖拽
- ⌨️ **键盘输入**：输入文字、快捷键
- 🖥️ **操控任意 GUI**：浏览器、应用程序等

---

## 开启条件

| 要求 | 说明 |
|------|------|
| 订阅要求 | Claude Pro 或 Max 会员 |
| 软件版本 | Claude Code Desktop（桌面版）|
| 操作系统 | macOS（Windows/Linux 也支持）|
| 权限 | 辅助功能 + 屏幕录制权限 |

---

## 安装 Claude Code Desktop

**方式一：官网下载**

访问 [claude.ai/download](https://claude.ai/download)，选择 macOS 版本下载。

**方式二：命令行安装**

```bash
# 先安装 Claude Code CLI
curl -fsSL https://claude.ai/install.sh | bash

# 然后安装 Desktop 版本
claude desktop install
```

---

## macOS 权限设置

**第一步：授权辅助功能**

```
苹果菜单（）→ 系统设置 → 隐私与安全性 → 辅助功能
```
找到 Claude Code，打开开关 ✓

**第二步：授权屏幕录制**

```
苹果菜单（）→ 系统设置 → 隐私与安全性 → 屏幕录制
```
找到 Claude Code，打开开关 ✓

> 第一次运行时，macOS 会弹出权限请求框，点击「允许」即可。

---

## 基本使用方法

### 启动交互模式

```bash
# 进入项目目录
cd ~/Desktop/my-project

# 启动 Claude Code
claude
```

然后在对话框中用自然语言描述任务：

```
请帮我打开 Safari 浏览器，搜索「Python 教程」
```

```
截图看看我的桌面，帮我整理一下打开的窗口
```

```
帮我打开终端，运行 npm install
```

---

## 实用使用场景

### 场景 1：自动化日常操作

```
帮我打开邮件，找到今天所有未读邮件，总结一下
```

### 场景 2：辅助代码开发

```
打开 Xcode，帮我找到报错的那一行代码并修复
```

### 场景 3：网页自动化

```
打开 Chrome，访问 GitHub，帮我查看最新的 Issues
```

### 场景 4：文件管理

```
打开访达，帮我把桌面上的截图文件整理到「截图」文件夹里
```

### 场景 5：远程控制（2026 新功能）

```bash
# 开启远程控制会话
claude remote-control
```

这样你可以从 iPhone 发送任务，Mac 在后台自动执行。

---

## 安全注意事项

### 重要安全原则

1. **不要让 Claude 接触密码界面**
   - 避免让 Claude 看到 1Password、钥匙串等密码管理器
   - 不要在 Claude 操控时输入密码

2. **高风险操作前确认**
   - 删除文件、格式化等不可逆操作，Claude 会先征求确认
   - 可以随时按 `Ctrl+C` 中断操作

3. **敏感数据保护**
   - 如果屏幕上有银行卡号、身份证号等，先截断 Claude 的截图访问

4. **建议在虚拟机测试**
   - 测试新的自动化任务时，建议先在 macOS 虚拟机或测试环境中运行

---

## 常用操作命令

```bash
# 截图并分析屏幕
claude "截一张屏，告诉我现在屏幕上显示了什么"

# 执行自动化任务
claude "打开计算器，计算 1234 × 5678"

# 多步骤任务
claude "帮我：1. 打开文本编辑器 2. 新建文件 3. 写一首短诗 4. 保存到桌面"

# 远程控制模式
claude remote-control
```

---

## 与 API 使用的区别

| 功能 | Claude Code CLI | Claude Code Desktop |
|------|----------------|---------------------|
| 代码生成 | ✅ | ✅ |
| 文件读写 | ✅ | ✅ |
| 操控鼠标键盘 | ❌ | ✅ |
| 截图识别屏幕 | ❌ | ✅ |
| 需要订阅 | 可用 API Key | 需要 Pro/Max |

---

## 目前限制（Beta 阶段）

- Use Computer 功能仍在 **Beta 测试阶段**
- 部分复杂操作可能需要多次尝试
- macOS 系统版本建议 13.0（Ventura）或更高
- 某些受保护的系统 UI 可能无法操控

---

*更新时间：2026年3月*
