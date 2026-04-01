# 第02章：线性代数与微积分速成

> **本章目标：** 掌握理解 Transformer 所需的数学基础，重点是矩阵运算和反向传播（链式法则）。

---

## 1. 为什么要学数学？

你可能会问：我直接用 PyTorch，不用自己推导公式，为什么要学数学？

原因有三：
1. **面试会考**：面试官会问"为什么attention要除以√d_k"，这需要理解方差的概念
2. **Debug 需要**：当模型不收敛，你需要判断是梯度消失还是爆炸，需要数学直觉
3. **看论文需要**：CS336 的论文都有公式，不懂数学就无法读懂

---

## 2. 线性代数核心概念

### 2.1 向量和矩阵

```python
import numpy as np

# 向量：一维数组（可以理解为"一列数字"）
v = np.array([1, 2, 3])          # 3维向量

# 矩阵：二维数组（"一个表格"）
A = np.array([[1, 2, 3],
              [4, 5, 6],
              [7, 8, 9]])        # 3×3 矩阵，shape=(3,3)
```

**在深度学习中，向量和矩阵代表什么？**
- 一个词的 Embedding：768 维向量
- 一句话（10个词）的表示：10×768 矩阵
- 一个 batch（32句话）的表示：32×10×768 张量

### 2.2 矩阵乘法的几何意义

矩阵乘法 `y = Ax` 代表**线性变换**：把向量 x "旋转"、"缩放"到新的向量 y。

神经网络中，每一层的 `nn.Linear` 就是一个矩阵乘法：
```python
# y = xW + b（PyTorch 的 Linear 层）
# x: (batch, in_features)
# W: (in_features, out_features)
# y: (batch, out_features)
```

### 2.3 转置

```python
A = np.array([[1, 2, 3],
              [4, 5, 6]])  # shape: (2, 3)
A_T = A.T                  # shape: (3, 2)
```

在 Attention 中，`Q @ K.transpose(-2, -1)` 就是 Q·K^T，得到注意力分数矩阵。

### 2.4 向量点积与余弦相似度

```python
# 点积：两个向量的"相似度"度量
a = np.array([1, 0, 0])
b = np.array([0.9, 0.1, 0])
dot_product = np.dot(a, b)  # 0.9

# 余弦相似度：点积 / 两向量模长之积
def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
```

**理解 Attention 的本质**：Q·K^T 的每个元素就是 query 向量和 key 向量的点积，即"相似度分数"。

---

## 3. 微积分：梯度与反向传播

### 3.1 导数的直觉

**导数 = 函数在某点的斜率 = 输出如何随输入变化**

```python
# f(x) = x² 的导数 f'(x) = 2x
# 在 x=3 处，斜率是 6，意味着 x 增大 ε，f(x) 大约增大 6ε

import numpy as np

def f(x):
    return x ** 2

def numerical_gradient(f, x, h=1e-5):
    """数值梯度（用于验证理论梯度的正确性）"""
    return (f(x + h) - f(x - h)) / (2 * h)

print(numerical_gradient(f, 3))  # 约等于 6.0（理论值 2×3=6）
```

### 3.2 链式法则（神经网络的核心！）

链式法则：复合函数的导数 = 各层导数的乘积

```
前向传播：x → [层1] → h → [层2] → y → loss
反向传播：∂loss/∂x = (∂loss/∂y) × (∂y/∂h) × (∂h/∂x)
```

这就是 PyTorch 的 `.backward()` 在做的事情！

### 3.3 PyTorch 的自动微分

```python
import torch

x = torch.tensor(3.0, requires_grad=True)
y = x ** 2 + 2 * x + 1  # y = (x+1)²

# 反向传播：计算 dy/dx
y.backward()
print(x.grad)  # 2*(x+1) = 8.0

# 矩阵的梯度
W = torch.randn(3, 4, requires_grad=True)
x = torch.randn(2, 3)
y = x @ W                    # (2, 4)
loss = y.sum()
loss.backward()
print(W.grad.shape)           # (3, 4) - 与 W 形状相同
```

---

## 4. 常用数学函数

### Softmax

$$\text{softmax}(x_i) = \frac{e^{x_i}}{\sum_j e^{x_j}}$$

将任意数值转为概率分布（所有值非负，且和为1）。

```python
def softmax(x):
    # 数值稳定版本：减去最大值
    x = x - x.max()
    return np.exp(x) / np.exp(x).sum()
```

### Log-Softmax 和交叉熵

```python
# 训练时计算 loss 实际用的是 log_softmax + NLLLoss
# 等价于 cross_entropy_loss

# 手动实现
def cross_entropy(logits, target):
    log_probs = logits - torch.log(torch.exp(logits).sum())
    return -log_probs[target]
```

---

## 5. 面试中的数学题

**Q：为什么 attention 要除以 √d_k？**

A：数学证明：若 q, k 的各分量独立地服从均值0、方差1的分布，则它们的点积 q·k 是 d_k 个独立随机变量的和，方差为 d_k。为了让点积的方差保持在1，需要除以 √d_k（方差的平方根）。这样 softmax 的输入不会因为 d_k 增大而变得过大，避免梯度消失。

---

## 资源推荐

- [3Blue1Brown 线性代数系列](https://www.bilibili.com/video/BV1ys411472E) — 最好看的线性代数可视化教程
- [3Blue1Brown 微积分系列](https://www.bilibili.com/video/BV1Gx411g7n4) — 直觉理解微积分
- [CS231n Notes - Linear Algebra Review](https://cs231n.github.io/python-numpy-tutorial/) — 斯坦福机器学习课程的数学复习

**→ 下一章：[概率统计与信息论基础](../03_概率统计与信息论基础/README.md)**
