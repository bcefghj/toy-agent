# 第03章：概率统计与信息论基础

> **本章目标：** 理解语言模型训练中的概率论基础，尤其是交叉熵损失函数的来龙去脉。

---

## 1. 概率基础

### 1.1 概率分布

语言模型的本质是对文本建立**概率分布**。

```python
import numpy as np

# 语言模型输出：每个词出现的概率
vocab = ["the", "cat", "sat", "on", "mat"]
probs = np.array([0.3, 0.2, 0.25, 0.15, 0.1])
print(probs.sum())  # 1.0（概率和为1）

# 按概率采样（文本生成）
next_word = np.random.choice(vocab, p=probs)
```

### 1.2 条件概率

语言模型学习的是**条件概率**：给定前面的词，下一个词的概率。

$$P(\text{"World"} | \text{"Hello"}) = ?$$

```python
# 语言模型的整个句子概率
# P("The cat sat") = P("The") × P("cat"|"The") × P("sat"|"The cat")
# 这叫"链式法则"（概率版本）
```

---

## 2. 信息论：理解损失函数

### 2.1 信息量（Surprisal）

$$I(x) = -\log_2 P(x)$$

- 概率越低的事件，发生了携带的信息量越大
- "太阳从东边升起"（P≈1）→ 信息量≈0 bits
- "今天下红色的雨"（P≈0）→ 信息量很大

### 2.2 熵（Entropy）

$$H(P) = -\sum_x P(x) \log P(x)$$

熵 = 信息量的期望 = 分布的"不确定性"

```python
def entropy(probs):
    probs = np.array(probs)
    return -np.sum(probs * np.log2(probs + 1e-10))

# 完全确定（只有一种可能）：熵为0
print(entropy([1.0, 0.0, 0.0]))  # ≈ 0.0

# 完全随机（均匀分布）：熵最大
print(entropy([0.25, 0.25, 0.25, 0.25]))  # = 2.0 bits
```

### 2.3 交叉熵（Cross-Entropy）—— 语言模型的损失函数！

$$H(P, Q) = -\sum_x P(x) \log Q(x)$$

P 是真实分布（实际答案），Q 是模型预测的分布。

**训练语言模型时：**
- P = one-hot（真实的下一个词，100%概率）
- Q = 模型输出的概率分布
- 损失 = -log Q(真实词) （P是one-hot所以只有真实词那一项非零）

```python
def cross_entropy_loss(logits, true_label):
    """
    logits: 模型输出的原始分数（未经softmax）
    true_label: 真实答案的索引
    """
    # 1. Softmax 转概率
    probs = np.exp(logits) / np.exp(logits).sum()
    
    # 2. 取真实答案的概率
    true_prob = probs[true_label]
    
    # 3. 负对数
    return -np.log(true_prob)

# 示例：词表3个词，真实答案是第1个
logits = np.array([2.0, 1.0, 0.1])
print(cross_entropy_loss(logits, 0))  # 约 0.42（模型预测基本正确，loss小）
print(cross_entropy_loss(logits, 2))  # 约 2.45（模型预测错了，loss大）
```

### 2.4 困惑度（Perplexity）—— 语言模型的评估指标

$$\text{Perplexity} = e^{H(P,Q)} = e^{\text{loss}}$$

```python
# 如果模型的loss=2.3，那么perplexity=e^2.3≈10
# 意思是：模型在预测下一个词时，平均相当于在10个词中随机猜
# perplexity越低越好

import math
loss = 2.3
perplexity = math.exp(loss)
print(f"Perplexity: {perplexity:.1f}")  # 10.0
```

---

## 3. 采样方法（文本生成）

### 3.1 Temperature 采样

```python
def temperature_sampling(logits, temperature=1.0):
    """
    temperature > 1: 分布更平滑，输出更随机/有创意
    temperature < 1: 分布更尖锐，输出更确定/保守
    temperature → 0: 接近 greedy decoding（总选最高概率）
    """
    logits = logits / temperature
    probs = softmax(logits)
    return np.random.choice(len(probs), p=probs)
```

### 3.2 Top-k 采样

只从概率最高的 k 个词中采样，忽略长尾词汇。

### 3.3 Top-p（Nucleus）采样

动态选择最小的词集合，使其累积概率达到 p。比 top-k 更自适应。

---

## 4. 面试题

**Q：为什么语言模型用交叉熵而不是均方误差（MSE）作为损失？**

A：语言模型的输出是离散的概率分布（词表上的分类问题）。交叉熵是分类任务的自然损失函数，其梯度性质好（logistic回归可以证明梯度线性）。MSE对概率值的不对称性（接近0和接近1时的性质不同）处理不好，且理论上不如交叉熵对应最大似然估计目标。

**→ 下一章：[机器学习基础](../04_机器学习基础/README.md)**
