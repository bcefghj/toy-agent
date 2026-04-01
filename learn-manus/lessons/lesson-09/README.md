# 第09课：环境搭建 —— 跑通 OpenManus

> **核心一句话**：从零安装到第一次运行，亲眼看到 AI Agent 自主完成任务的那一刻。

---

## ⚠️ 开始之前

本课需要：
- 电脑（Mac / Windows / Linux 均可）
- 网络连接
- 一个 LLM API Key（OpenAI 或国内替代）
- 大约 1-2 小时时间

**如果遇到问题**：直接去 [OpenManus Issues](https://github.com/FoundationAgents/OpenManus/issues) 搜索，大概率别人遇到过。

---

## 🛠️ 第一步：安装 Python 环境

OpenManus 需要 **Python 3.12 或更高版本**。

### 检查你的 Python 版本

打开终端（Mac 的 Terminal，Windows 的 CMD 或 PowerShell），输入：

```bash
python --version
# 或
python3 --version
```

如果看到 `Python 3.12.x` 或更高，可以跳过安装步骤。

### 安装 Python（如果版本不够）

推荐去官网下载：https://www.python.org/downloads/

---

## 📦 第二步：安装 Conda（推荐）

**为什么用 Conda？**  
Conda 可以创建"虚拟环境"，让不同项目的依赖互不干扰，像给每个项目一个独立的小房间。

下载 Miniconda（轻量版）：https://docs.conda.io/en/latest/miniconda.html

安装后，创建 OpenManus 专用环境：

```bash
# 创建虚拟环境（名字叫 open_manus，Python版本 3.12）
conda create -n open_manus python=3.12

# 激活这个环境
conda activate open_manus

# 你会看到命令行前面出现 (open_manus)
```

---

## 📥 第三步：下载 OpenManus

```bash
# 克隆代码仓库
git clone https://github.com/FoundationAgents/OpenManus.git

# 进入项目目录
cd OpenManus

# 查看文件结构
ls
```

你应该看到类似这样的目录：
```
OpenManus/
├── app/              # 核心代码
├── config/           # 配置文件
├── main.py           # 主入口
├── requirements.txt  # 依赖列表
└── README.md         # 说明文档
```

---

## ⚙️ 第四步：安装依赖

```bash
# 确保在 OpenManus 目录里
# 确保 conda 环境已激活

pip install -r requirements.txt

# 这会安装所有需要的 Python 包，需要几分钟
```

### 安装浏览器控制工具

```bash
playwright install
```

这会下载 Chromium 浏览器，让 OpenManus 能自动控制浏览器。

---

## 🔑 第五步：配置 API Key

```bash
# 复制配置文件模板
cp config/config.example.toml config/config.toml

# 用编辑器打开 config.toml
# Mac 用 open config.toml
# 或者直接用记事本/VS Code 打开
```

打开 `config.toml`，找到并修改这几行：

```toml
[llm]
model = "gpt-4o"                          # 使用的模型
base_url = "https://api.openai.com/v1"   # API地址
api_key = "sk-你的API密钥"               # 填入你的Key
max_tokens = 8192
temperature = 0.0
```

### 没有 OpenAI Key 怎么办？

**国内替代方案**（通常便宜很多）：

| 服务 | API 地址 | 推荐模型 |
|------|---------|---------|
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` |
| 阿里云百炼 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-max` |
| 月之暗面 | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` |

以 DeepSeek 为例：
```toml
[llm]
model = "deepseek-chat"
base_url = "https://api.deepseek.com/v1"
api_key = "sk-你的DeepSeek密钥"
max_tokens = 8192
temperature = 0.0
```

---

## 🚀 第六步：运行！

```bash
python main.py
```

你会看到：
```
OpenManus is starting...
Enter your task (or 'exit' to quit):
```

### 第一个任务：试试简单的

输入：
```
搜索一下今天的全球AI新闻，给我总结3条最重要的
```

然后观察 OpenManus 的工作过程：
- 它会自己思考（显示 Thought）
- 它会调用工具（显示 Action：web_search）
- 它会看结果（显示 Observation）
- 最后给你回答

---

## 🔍 理解运行日志

OpenManus 运行时会输出很多信息，这是正常的：

```
[Thought] 我需要搜索今天的AI新闻...
[Action] 调用 web_search，参数：{"query": "2026 AI news today"}
[Observation] 搜索结果：1. xxx  2. xxx  3. xxx...
[Thought] 我得到了搜索结果，现在整理最重要的3条...
[Final Answer] 今日最重要的AI新闻：
1. ...
2. ...
3. ...
```

**这正是 ReAct 框架的工作过程！** 你在第05课学到的，现在能看到实物了。

---

## ❗ 常见问题排查

### 问题1：`pip install` 失败

```bash
# 换国内源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题2：`playwright install` 很慢

这是正常的，Chromium 比较大（几百MB），耐心等待。  
如果实在太慢，可以先跳过，用不需要浏览器的任务测试。

### 问题3：API Key 报错 `AuthenticationError`

检查：
- Key 是否填写正确（没有多余空格）
- Key 是否有余额
- `base_url` 是否和你的 Key 匹配

### 问题4：`ModuleNotFoundError`

```bash
# 确认你在正确的 conda 环境里
conda activate open_manus
pip install -r requirements.txt
```

---

## 🎉 恭喜！你的第一个 AI Agent 跑起来了

记录一下这个时刻——你刚刚：
1. 搭建了一个真实的 AI Agent 开发环境
2. 跑通了 OpenManus（55k+ Star 的开源项目）
3. 亲眼看到了 ReAct 循环在真实系统中运行

这已经是大多数人没有做到的事了。

---

## 💭 思考题

1. 运行过程中，OpenManus 调用了哪些工具？把你观察到的工具名列出来。
2. 从 Thought 到 Action 到 Observation，你能看出 ReAct 框架的影子吗？
3. 整个运行过程花了多少时间？为什么 AI Agent 比直接问 ChatGPT 慢？

---

## 📝 本课小结

| 步骤 | 命令/操作 |
|------|---------|
| 创建环境 | `conda create -n open_manus python=3.12` |
| 下载代码 | `git clone https://github.com/FoundationAgents/OpenManus.git` |
| 安装依赖 | `pip install -r requirements.txt` |
| 安装浏览器 | `playwright install` |
| 配置Key | 编辑 `config/config.toml` |
| 运行 | `python main.py` |

---

## ➡️ 下一课预告

[第10课：读懂 OpenManus 源码结构](../lesson-10/README.md)

能跑起来了，下一步是看懂它的代码结构，知道每个文件夹在做什么——这是能把项目写进简历的关键一步。
