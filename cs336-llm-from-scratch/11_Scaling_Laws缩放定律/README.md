# 第11章：Scaling Laws（缩放定律）

> **本章目标：** 理解大模型的缩放规律，学会用小实验预测大实验结果。这是 CS336 作业3的核心内容。

---

## 1. 什么是 Scaling Laws？

**缩放定律**描述了模型性能（loss）与以下三个变量之间的定量关系：
- **N**：模型参数量
- **D**：训练数据量（token数）
- **C**：计算量（FLOPs）

**核心发现**：在足够大的范围内，loss 与这些变量呈**幂律关系**：

$$L(N) \approx \left(\frac{N_c}{N}\right)^{\alpha_N}$$

这意味着在对数-对数坐标系中，是一条直线！

---

## 2. OpenAI Scaling Laws（2020）

**论文**：[Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361)，Kaplan et al., 2020

**主要发现**：
1. Loss 随参数量 N 的增大而减小，幂律关系：$L \propto N^{-0.076}$
2. Loss 随数据量 D 的增大而减小
3. 参数量比数据量对性能的影响更大（当时这是错误结论！）
4. 存在最优的 N/D 比例

---

## 3. Chinchilla Scaling Laws（2022）⭐

**论文**：[Training Compute-Optimal Large Language Models](https://arxiv.org/abs/2203.15556)，Hoffmann et al., 2022（DeepMind）

**这篇论文修正了之前的结论，影响深远！**

### 核心结论：

> **最优训练点**：数据量 D ≈ 20 × 参数量 N

即对于一个 N 参数的模型，训练 20N 个 token 是计算最优的。

| 模型 | 参数量 | 按Chinchilla应训练 | 实际训练 |
|------|--------|-------------------|---------|
| GPT-3 | 175B | 3.5T tokens | 300B tokens ← 数据不足！ |
| Chinchilla | 70B | 1.4T tokens | 1.4T tokens ✅ |
| Llama 3 | 8B | 160B tokens | 15T tokens ← 超过Chinchilla最优 |

### 为什么 Llama 3 训练远超 Chinchilla 最优？

Chinchilla 的"最优"是指**单次训练的计算最优**（相同FLOPs下loss最低）。  
但对于**推理效率**，更小的模型更好（推理便宜）。  
所以实践中愿意用更多数据训练更小的模型（Llama 3 策略）。

---

## 4. 缩放定律的实际应用

### 4.1 用小实验预测大实验（CS336 作业3的核心！）

```python
import numpy as np
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt

def power_law(n, a, alpha):
    """幂律函数：L = a * N^(-alpha)"""
    return a * n ** (-alpha)

# 小实验数据（参数量 → 最终loss）
param_counts = np.array([1e6, 5e6, 1e7, 5e7, 1e8])
losses = np.array([3.8, 3.2, 2.9, 2.5, 2.3])

# 拟合幂律曲线
popt, _ = curve_fit(power_law, param_counts, losses, p0=[10, 0.1])
a, alpha = popt
print(f"拟合结果：L = {a:.2f} × N^(-{alpha:.3f})")

# 预测：1B 参数模型的 loss
predicted_loss = power_law(1e9, a, alpha)
print(f"预测1B模型loss：{predicted_loss:.3f}")
```

### 4.2 IsoFLOP 曲线（CS336 作业3使用的方法）

给定固定计算量 C，找到最优的 N（参数量）和 D（数据量）组合：

```python
# 计算量约等于：C ≈ 6 × N × D（训练时每个token需要约6N次浮点运算）
# 固定 C，在不同 N 下找最小 loss

def compute_optimal_allocation(total_flops):
    """
    Chinchilla 最优分配
    在固定计算量 C = 6ND 下，最优 N 和 D
    """
    # Chinchilla 结论：D_optimal = 20 * N_optimal
    # 代入 C = 6ND：C = 6N × 20N = 120N²
    N_optimal = np.sqrt(total_flops / 120)
    D_optimal = 20 * N_optimal
    return N_optimal, D_optimal

C = 6e22  # 大约 GPT-3 的计算量
N_opt, D_opt = compute_optimal_allocation(C)
print(f"最优参数量：{N_opt/1e9:.1f}B")
print(f"最优数据量：{D_opt/1e9:.0f}B tokens")
```

---

## 5. 面试题

**Q：什么是 Chinchilla Scaling Law，它的主要结论是什么？**

A：2022年DeepMind提出的缩放定律论文，修正了之前认为"更大模型总是更好"的结论。核心发现：在固定计算预算下，最优策略是训练**更小的模型+更多的数据**，最优数据量约为参数量的20倍。这催生了Llama等"小而精"模型的流行。

**Q：Scaling Law 在实际工程中怎么用？**

A：实际大规模训练前，先用小模型（1M-100M参数）做一系列实验，拟合loss随N和D变化的幂律曲线。然后外推预测：给定目标计算预算，什么规模的模型/数据量组合能达到最低loss？这样可以在不浪费亿级美元计算资源的情况下做决策。

**→ 下一章：[数据工程-爬取清洗与过滤](../12_数据工程-爬取清洗与过滤/README.md)**
