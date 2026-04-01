# 🤖 从零学 Manus —— 直到写进简历

> **"理解 AI Agent，从第一行代码到第一次面试。"**

[![GitHub stars](https://img.shields.io/github/stars/bcefghj/learn-manus?style=social)](https://github.com/bcefghj/learn-manus)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/bcefghj/learn-manus/pulls)

---

## ✨ 这个仓库是什么？

2025年3月，一个叫 **Manus** 的 AI 产品横空出世，被称为"世界第一个通用AI智能体"。  
它能自主上网、写代码、分析数据、规划旅行……几乎什么都能做，刷爆了整个科技圈。

**但是——它到底是怎么工作的？**  
作为一个完全没有AI基础的人，能不能学懂？  
学了之后，能不能写进简历，在面试中讲出来？

**这个仓库的答案是：能。**

---

## 🎯 学习目标

```
入门 → 理解原理 → 动手实现 → 简历项目 → 面试无懈可击
```

完成本课程后，你将能够：

- ✅ 向任何人解释 Manus / AI Agent 是什么、怎么工作的
- ✅ 独立搭建一个简化版的 Manus（Mini-Manus）
- ✅ 在简历上写："基于 OpenManus 框架开发了具备工具调用、任务规划能力的 AI 智能体"
- ✅ 自信回答面试官关于 AI Agent、RAG、Tool Calling 的所有问题

---

## 📚 课程大纲（16节课）

### 第一阶段：认知启蒙（第1-3课）
> 目标：搞清楚"Manus是什么"，建立正确的心智模型

| 课程 | 标题 | 核心一句话 |
|------|------|-----------|
| [第01课](lessons/lesson-01/README.md) | 🌍 Manus 横空出世：AI 改变了什么？ | 理解为什么 Manus 让全世界沸腾 |
| [第02课](lessons/lesson-02/README.md) | 🧠 什么是 AI Agent？和 ChatGPT 的本质区别 | Agent = 会自己行动的 AI |
| [第03课](lessons/lesson-03/README.md) | 🔬 Manus 技术架构全景图 | 四大模块：规划、执行、记忆、验证 |

### 第二阶段：核心技术（第4-8课）
> 目标：深度理解 AI Agent 的每个核心组件

| 课程 | 标题 | 核心一句话 |
|------|------|-----------|
| [第04课](lessons/lesson-04/README.md) | 🔧 Tool Calling：AI 的手和脚 | LLM 如何调用现实世界的工具 |
| [第05课](lessons/lesson-05/README.md) | 🔄 ReAct 框架：思考→行动→观察的循环 | Agent 的核心工作循环 |
| [第06课](lessons/lesson-06/README.md) | 📋 任务规划：把大问题拆成小步骤 | Planning = 战略家 |
| [第07课](lessons/lesson-07/README.md) | 🧩 记忆系统：短期记忆 vs 长期记忆 | 上下文窗口 + 向量数据库 |
| [第08课](lessons/lesson-08/README.md) | 🔍 RAG：让 AI 拥有外部知识库 | 检索增强生成全流程 |

### 第三阶段：动手实战（第9-13课）
> 目标：从零搭建你自己的 Mini-Manus

| 课程 | 标题 | 核心一句话 |
|------|------|-----------|
| [第09课](lessons/lesson-09/README.md) | ⚙️ 环境搭建：跑通 OpenManus | 从 Git clone 到第一次运行 |
| [第10课](lessons/lesson-10/README.md) | 🏗️ 读懂 OpenManus 源码结构 | 知道每个文件夹在做什么 |
| [第11课](lessons/lesson-11/README.md) | 🛠️ 给你的 Agent 加一个新工具 | 扩展工具库：写自己的 Tool |
| [第12课](lessons/lesson-12/README.md) | 🤝 多 Agent 协作：让 AI 们分工合作 | 主 Agent + 子 Agent 架构 |
| [第13课](lessons/lesson-13/README.md) | 🔒 安全与边界：防止 AI 出错 | 沙箱、权限控制、错误恢复 |

### 第四阶段：简历项目（第14-15课）
> 目标：做出一个可以写进简历的完整项目

| 课程 | 标题 | 核心一句话 |
|------|------|-----------|
| [第14课](lessons/lesson-14/README.md) | 🚀 项目实战：Mini-Manus 完整实现 | 从零到有，你的第一个 AI Agent |
| [第15课](lessons/lesson-15/README.md) | 📝 简历怎么写、项目怎么包装 | 让面试官眼前一亮的表达方式 |

### 第五阶段：面试制胜（第16课）
> 目标：面试所有可能问到的问题，全部能答

| 课程 | 标题 | 核心一句话 |
|------|------|-----------|
| [第16课](lessons/lesson-16/README.md) | 🎯 面试题全集：100个问答 | 不被任何问题难倒 |

---

## 🗂️ 仓库结构

```
learn-manus/
├── README.md                    # 你现在在这里
├── lessons/                     # 16节课的完整内容
│   ├── lesson-01/               # 每节课一个文件夹
│   │   ├── README.md            # 课程正文（理论讲解）
│   │   └── notes.md             # 课后笔记模板
│   └── ...
├── projects/
│   └── mini-manus/              # 第14课完整项目代码
├── interview/                   # 面试题库（独立文件）
│   ├── 基础概念题.md
│   ├── 技术原理题.md
│   ├── 项目经验题.md
│   └── 系统设计题.md
├── code-examples/               # 关键代码示例
└── assets/                      # 图片、图表资源
```

---

## 🚀 如何开始

**完全零基础？从第1课开始，每天1节，16天学完。**

```bash
# 第一步：克隆这个仓库
git clone https://github.com/bcefghj/learn-manus.git
cd learn-manus

# 第二步：从第一课开始
open lessons/lesson-01/README.md
```

> **需要的基础**：会用电脑，会打字，对 AI 感兴趣。  
> Python 基础会更好，但第9课之前完全不需要写代码。

---

## 💡 灵感来源

- [Manus 官方](https://manus.im) — 那个改变世界的产品
- [OpenManus](https://github.com/FoundationAgents/OpenManus) — 55k+ ⭐ 开源复刻版
- [learn-claude-code](https://github.com/shareAI-lab/learn-claude-code) — 41k+ ⭐ 优秀的学习型项目

---

## 📖 参考资料

| 资源 | 描述 |
|------|------|
| [OpenManus GitHub](https://github.com/FoundationAgents/OpenManus) | 主要学习对象，55k+ Star |
| [Manus 技术架构解析](https://blog.csdn.net/2401_85373691/article/details/146187613) | 多智能体架构深度解析 |
| [ReAct论文](https://arxiv.org/abs/2210.03629) | ReAct框架原始论文 |
| [AI Agent面试指南](https://github.com/Lau-Jonathan/LLM-Agent-Interview-Guide) | 面试题参考 |
| [OpenManus教程 (Medium)](https://medium.com/@cch.chichieh/openmanus-tutorial-how-to-build-your-custom-ai-agent-in-2025-beginners-guide-a3476af62056) | 英文入门教程 |

---

## ⭐ 如果这个仓库帮到了你

请给个 Star ⭐ ，让更多人能找到它。

---

*Made with ❤️ for every beginner who wants to understand AI Agents.*
