# 🚀 从零开始学斯坦福CS336 — 手搓大模型完全指南

> **目标：从零基础出发，完整复现斯坦福CS336课程，最终能在简历上写下"从零搭建大语言模型"，并自信地在面试中介绍该项目。**

<div align="center">

![GitHub stars](https://img.shields.io/github/stars/bcefghj/cs336-llm-from-scratch?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)
![Progress](https://img.shields.io/badge/进度-持续更新-green?style=for-the-badge)

</div>

---

## 📖 这个项目是什么？

斯坦福大学 **CS336: Language Modeling from Scratch** 是目前全球最硬核的大语言模型课程之一，由 Percy Liang 和 Tatsunori Hashimoto 主讲。课程要求学生**从第一行代码开始**，一步步手写出一个完整的大语言模型，包括：

- ✅ 自己实现 BPE 分词器
- ✅ 手写 Transformer 架构（不调用任何高级库）
- ✅ 实现 Flash Attention（Triton GPU 内核）
- ✅ 构建分布式训练框架
- ✅ 处理 TB 级真实网络数据
- ✅ 完成 RLHF / DPO 对齐训练

这个 repo 是我从**零基础**出发，跟随CS336课程自学的全程记录与整理，每一章都有：

- 📚 **核心概念讲解**（用大白话解释）
- 💻 **可运行的代码示例**
- 🎯 **面试必考题与答案**
- 📝 **学习笔记与踩坑记录**

---

## 🗺️ 学习路线图

```
阶段一：打好基础 (第00-05章)
├── 00 写给小白的入门指南
├── 01 Python基础与环境搭建
├── 02 线性代数与微积分速成
├── 03 概率统计与信息论基础
├── 04 机器学习基础
└── 05 深度学习与PyTorch入门

阶段二：核心技术 (第06-08章)
├── 06 Transformer架构深度解析
├── 07 分词器BPE从零实现
└── 08 从零实现完整Transformer语言模型  ⭐ CS336 Assignment 1

阶段三：系统优化 (第09-11章)
├── 09 GPU系统优化与FlashAttention  ⭐ CS336 Assignment 2
├── 10 分布式训练与并行策略
└── 11 Scaling Laws 缩放定律  ⭐ CS336 Assignment 3

阶段四：数据工程 (第12-14章)
├── 12 数据工程——爬取、清洗与过滤  ⭐ CS336 Assignment 4
├── 13 数据质量与去重
└── 14 模型评估与基准测试

阶段五：对齐与部署 (第15-17章)
├── 15 监督微调 SFT
├── 16 强化学习 RLHF 与 DPO  ⭐ CS336 Assignment 5
└── 17 推理优化与部署

阶段六：实战与面试 (第18-19章)
├── 18 完整项目实战
└── 19 面试准备与简历写法  ← 最终目标
```

---

## 📊 章节总览

| # | 章节 | 预计学时 | 难度 | 对应CS336 |
|---|------|---------|------|-----------|
| 00 | [写给小白的入门指南](./00_写给小白的入门指南/README.md) | 2h | ⭐ | 概述 |
| 01 | [Python基础与环境搭建](./01_Python基础与环境搭建/README.md) | 8h | ⭐⭐ | 前置 |
| 02 | [线性代数与微积分速成](./02_线性代数与微积分速成/README.md) | 10h | ⭐⭐ | 前置 |
| 03 | [概率统计与信息论基础](./03_概率统计与信息论基础/README.md) | 8h | ⭐⭐ | 前置 |
| 04 | [机器学习基础](./04_机器学习基础/README.md) | 10h | ⭐⭐⭐ | 前置 |
| 05 | [深度学习与PyTorch入门](./05_深度学习与PyTorch入门/README.md) | 15h | ⭐⭐⭐ | Lecture 2 |
| 06 | [Transformer架构深度解析](./06_Transformer架构深度解析/README.md) | 12h | ⭐⭐⭐⭐ | Lecture 3-4 |
| 07 | [分词器BPE从零实现](./07_分词器BPE从零实现/README.md) | 8h | ⭐⭐⭐ | Lecture 1, A1 |
| 08 | [从零实现完整Transformer语言模型](./08_从零实现完整Transformer语言模型/README.md) | 20h | ⭐⭐⭐⭐⭐ | A1 核心 |
| 09 | [GPU系统优化与FlashAttention](./09_GPU系统优化与FlashAttention/README.md) | 20h | ⭐⭐⭐⭐⭐ | A2 核心 |
| 10 | [分布式训练与并行策略](./10_分布式训练与并行策略/README.md) | 15h | ⭐⭐⭐⭐ | Lecture 7-8, A2 |
| 11 | [Scaling Laws缩放定律](./11_Scaling_Laws缩放定律/README.md) | 10h | ⭐⭐⭐⭐ | Lecture 9, A3 |
| 12 | [数据工程-爬取清洗与过滤](./12_数据工程-爬取清洗与过滤/README.md) | 15h | ⭐⭐⭐ | Lecture 13, A4 |
| 13 | [数据质量与去重](./13_数据质量与去重/README.md) | 10h | ⭐⭐⭐ | Lecture 14, A4 |
| 14 | [模型评估与基准测试](./14_模型评估与基准测试/README.md) | 8h | ⭐⭐⭐ | Lecture 12 |
| 15 | [监督微调SFT](./15_监督微调SFT/README.md) | 10h | ⭐⭐⭐⭐ | Lecture 14, A5 |
| 16 | [强化学习RLHF与DPO](./16_强化学习RLHF与DPO/README.md) | 15h | ⭐⭐⭐⭐⭐ | Lecture 15-17, A5 |
| 17 | [推理优化与部署](./17_推理优化与部署/README.md) | 8h | ⭐⭐⭐⭐ | Lecture 10 |
| 18 | [完整项目实战](./18_完整项目实战/README.md) | 30h | ⭐⭐⭐⭐⭐ | 综合 |
| 19 | [面试准备与简历写法](./19_面试准备与简历写法/README.md) | 5h | ⭐⭐⭐ | 应用 |

**总预计学时：约 219 小时（约 3-4 个月，每天 2-3 小时）**

---

## 🎯 学完后你能做什么？

### 简历上可以这样写：

```
项目：从零实现大语言模型（Stanford CS336 课程实践）
技术栈：Python · PyTorch · Triton · CUDA · Transformers
• 从零实现 BPE 分词器，支持 Unicode 多语言文本，词表大小可配置
• 手写 Transformer 解码器架构（RMSNorm、RoPE、GQA、SwiGLU），在 TinyStories 数据集训练验证
• 用 Triton 实现 Flash Attention 2，相比 naive attention 节省 40%+ 显存
• 构建分布式数据并行（DDP）训练框架，支持多 GPU 梯度同步
• 处理 Common Crawl 原始数据，实现 URL 过滤、质量评分、MinHash 去重完整流水线
• 实现 SFT + GRPO 强化学习训练，在数学推理任务上提升模型准确率 XX%
```

### 面试中可以回答的问题：
- Transformer 的 attention 机制是怎么工作的？为什么要 scale by √d_k？
- BPE 分词器的训练过程是什么？为什么不直接用字符级别？
- Flash Attention 为什么比 naive attention 省显存？核心思想是什么？
- Scaling Law 是什么？怎么用它来规划训练计算量？
- RLHF 和 DPO 的区别是什么？各有什么优缺点？
- ... （详见[第19章](./19_面试准备与简历写法/README.md)，包含 100+ 道面试题）

---

## 🛠️ 环境要求

```bash
Python >= 3.10
PyTorch >= 2.0
CUDA >= 11.8（如果有 GPU）
triton >= 2.0（用于 FlashAttention 实现）
```

---

## 📚 官方资源

| 资源 | 链接 |
|------|------|
| CS336 官方主页 | https://cs336.stanford.edu/ |
| 2025年课程存档 | https://cs336.stanford.edu/spring2025/ |
| 官方作业1（基础） | https://github.com/stanford-cs336/assignment1-basics |
| 官方作业2（系统） | https://github.com/stanford-cs336/assignment2-systems |
| 官方讲义（2025） | https://github.com/stanford-cs336/spring2025-lectures |
| YouTube 视频 | 搜索 "Stanford CS336 2025" |

---

## 📝 学习建议

1. **不要跳过基础章节**——第01-05章看起来简单，但很多人在第08章卡住是因为基础不扎实
2. **动手敲代码**——只看不写等于没学，每章都有配套代码，务必自己跑一遍
3. **善用官方资源**——CS336的作业PDF本身就是极好的教材
4. **记录踩坑**——遇到bug不要只是解决，要写下来，面试时这是很好的素材
5. **控制LLM使用**——学习阶段尽量自己思考，不要一遇到不懂就去问AI

---

## ⭐ 如果这个项目对你有帮助，请给个 Star！

---

*本项目基于斯坦福大学CS336课程内容整理，仅用于学习目的。*
