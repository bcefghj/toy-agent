# 第00章：写给小白的入门指南

> **本章目标：** 了解这门课在讲什么、学完能干什么，以及你需要准备什么。

---

## 🤔 什么是大语言模型（LLM）？

你每天用的 ChatGPT、Claude、文心一言，本质上都是**大语言模型（Large Language Model，LLM）**。

用最简单的话说：

> **大语言模型就是一个"预测下一个词"的程序。**

当你输入"今天天气真"，它会预测下一个词最可能是"好"，然后再预测"好"之后最可能是什么……如此循环，就生成了一段流畅的文字。

听起来很简单对吗？但这个"预测"背后，需要：
- 数以千亿的参数
- 数万亿词的训练数据
- 数百万美元的计算费用
- 精妙的数学和工程设计

**CS336 课程就是教你从第一行代码开始，亲手搭建这套系统的每一个零件。**

---

## 🎯 CS336 是什么课程？

**Stanford CS336: Language Modeling from Scratch**

- **大学**：斯坦福大学（Stanford University）
- **讲师**：Percy Liang（斯坦福 AI 实验室副主任）、Tatsunori Hashimoto
- **难度**：斯坦福最硬核的 AI 课程之一
- **类比**：就像操作系统课让你从零写一个 Linux，这门课让你从零写一个 GPT

### 课程的五大作业：

| 作业 | 内容 | 你会学到 |
|------|------|---------|
| **作业1：基础** | 手写分词器 + Transformer + 训练循环 | 模型是怎么"思考"的 |
| **作业2：系统** | GPU优化 + Flash Attention + 分布式训练 | 模型是怎么"加速"的 |
| **作业3：缩放** | 拟合 Scaling Law | 模型是怎么"变大"的 |
| **作业4：数据** | 处理真实网络数据 | 模型是怎么"进食"的 |
| **作业5：对齐** | SFT + 强化学习 | 模型是怎么"变乖"的 |

---

## 🗺️ 学习路线全景图

```
你现在在这里
     ↓
[基础知识] Python + 数学 + ML基础
     ↓
[核心技术] Transformer 架构 + 手写LLM
     ↓
[工程优化] GPU加速 + 分布式训练
     ↓
[数据工程] 数据处理流水线
     ↓
[对齐技术] RLHF / DPO
     ↓
[面试就绪] 可以在简历上写、面试中讲
```

---

## ❓ 我完全没基础可以学吗？

**可以，但需要额外时间。**

CS336 官方要求学生已经有：
- Python 编程经验
- 深度学习基础（PyTorch）
- 线性代数和概率论基础

**这个学习路线已经把这些前置知识包含进来了**（第01-05章），所以即使你是完全零基础也可以跟着走，只是需要多花一些时间在基础章节上。

### 诚实的评估：

| 你的情况 | 完成时间估算 |
|---------|------------|
| 有Python + ML基础 | 2-3 个月 |
| 只有Python基础 | 3-4 个月 |
| 完全零基础 | 5-6 个月 |

---

## 💻 需要什么样的电脑？

### 最低配置（可以开始学）：
- 普通笔记本电脑
- 8GB 内存
- 用 Google Colab 免费 GPU

### 推荐配置（做完整实验）：
- NVIDIA GPU（RTX 3060 或更好）
- 16GB+ 内存
- 或使用云GPU（约 ¥50-200/天）

### 云GPU推荐：
- **Google Colab Pro**：约 ¥70/月，有 A100（推荐入门）
- **AutoDL**：国内最便宜，约 ¥2-5/小时
- **RunPod**：国际主流，约 $0.4/小时

---

## 🔧 学习前的准备

### 第一步：安装环境
```bash
# 安装 Miniconda（Python 包管理器）
# 去 https://docs.conda.io/en/latest/miniconda.html 下载

# 创建虚拟环境
conda create -n cs336 python=3.10
conda activate cs336

# 安装基础包
pip install torch torchvision torchaudio
pip install numpy matplotlib jupyter notebook
pip install transformers datasets
```

### 第二步：学会用 Git
```bash
# 克隆这个repo
git clone https://github.com/bcefghj/cs336-llm-from-scratch.git
cd cs336-llm-from-scratch
```

### 第三步：验证环境
```python
import torch
print(torch.__version__)           # 应该打印版本号
print(torch.cuda.is_available())   # 如果有 GPU，打印 True
```

---

## 📚 推荐的补充资源

### 视频教程（免费）：
- [3Blue1Brown - 神经网络系列](https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi) — 最好看的数学直觉入门
- [Andrej Karpathy - Let's build GPT from scratch](https://www.youtube.com/watch?v=kCc8FmEb1nY) — CS336 作业1前最好先看这个
- [CS336 官方 YouTube 播放列表](https://www.youtube.com/@stanford-nlp) — 课程本体

### 书籍：
- [《Build a Large Language Model from Scratch》- Sebastian Raschka](https://www.manning.com/books/build-a-large-language-model-from-scratch) — 最适合配合CS336的入门书
- [《动手学深度学习》- 李沐](https://zh.d2l.ai/) — 免费中文教材，强烈推荐

### 论文（先收藏，后面会读）：
- [Attention Is All You Need (2017)](https://arxiv.org/abs/1706.03762) — Transformer 原论文
- [Flash Attention (2022)](https://arxiv.org/abs/2205.14135) — GPU 优化核心论文
- [Scaling Laws for Neural Language Models (2020)](https://arxiv.org/abs/2001.08361) — 缩放定律论文

---

## ✅ 本章小结

1. **大语言模型 = 预测下一个词的超级复杂程序**
2. **CS336 = 从第一行代码开始手写这个程序**
3. **这个 repo = 帮你从零基础学完 CS336 并准备好面试**
4. **学完的标志 = 能在简历上写、能在面试中讲清楚每一个技术细节**

**准备好了就开始吧！→ [第01章：Python基础与环境搭建](../01_Python基础与环境搭建/README.md)**

---

## 🎤 面试金句

> "我通过完整跟进斯坦福CS336课程，从零实现了一个完整的大语言模型训练流水线，包括BPE分词器、Transformer架构、Flash Attention GPU内核，以及RLHF对齐训练，这让我对大模型的每一个细节都有深入的理解。"
