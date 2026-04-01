# Multi-Platform Search

> 从**小红书、GitHub、牛客**搜索相关内容，用 **MiniMax M2.5 AI** 智能总结回答你的问题。

## 工作原理

1. **搜索**：用 Playwright 驱动真实 Chromium 浏览器，通过百度搜索三个平台的内容（避免反爬）
2. **抓取**：解析百度跳转链接，抓取页面正文
3. **总结**：将搜索结果发送给 MiniMax M2.5，生成结构化中文回答

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

### 2. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入你的 MiniMax API Key
```

### 3. 运行

**交互式模式**（推荐）：

```bash
python interactive.py
```

启动后持续输入问题，无需重复运行命令：

```
请输入你的问题 > Python 面试常见算法题
请输入你的问题 > fast 如何准备秋招
请输入你的问题 > n5 React hooks 最佳实践
```

**命令行模式**：

```bash
# 基本用法
python search.py "Python 面试常见算法题"

# 每个平台返回 5 条结果
python search.py "如何准备秋招" -n 5

# 快速模式（不抓取页面详情，速度更快）
python search.py "React hooks 最佳实践" --no-fetch
```

## 交互式模式命令

| 命令 | 说明 |
|------|------|
| `<问题>` | 直接搜索 |
| `fast <问题>` | 快速模式，不抓取页面详情 |
| `n5 <问题>` | 每个平台返回 5 条结果 |
| `help` | 查看帮助 |
| `quit` | 退出 |

## 文件结构

```
multi-platform-search/
├── search.py          # 核心引擎（搜索 + AI 总结）
├── interactive.py     # 交互式命令行界面
├── requirements.txt   # Python 依赖
├── .env.example       # 环境变量模板
├── .gitignore
└── README.md
```

## 依赖

- [Playwright](https://playwright.dev/python/) — 浏览器自动化
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) — HTML 解析
- [MiniMax API](https://platform.minimax.io/) — AI 总结
- 搜索引擎：百度（稳定、无反爬）

## 注意事项

- 运行时会弹出 Chromium 浏览器窗口（正常现象，搜索完自动关闭）
- 每次搜索约需 30–60 秒
- API Key 请妥善保管，不要提交到代码仓库
