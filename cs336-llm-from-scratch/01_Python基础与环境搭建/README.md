# 第01章：Python基础与环境搭建

> **本章目标：** 搭建开发环境，掌握CS336所需的Python技能，能够熟练使用NumPy和矩阵操作。

---

## 🎯 学完本章你能做什么？

- [ ] 配置完整的 Python 开发环境（Conda + PyTorch）
- [ ] 熟练使用 NumPy 进行矩阵运算
- [ ] 理解 Python 的面向对象编程
- [ ] 能写出 Pythonic 的代码（不是"翻译成Python的C代码"）

---

## 1. 环境搭建

### 1.1 安装 Miniconda

Miniconda 是 Python 的包管理工具，可以创建独立的"虚拟环境"，避免不同项目的库版本冲突。

**Mac/Linux：**
```bash
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
```

**Windows：**
去 https://docs.conda.io/en/latest/miniconda.html 下载安装程序。

### 1.2 创建 CS336 虚拟环境

```bash
# 创建名为 cs336 的环境，使用 Python 3.10
conda create -n cs336 python=3.10 -y

# 激活环境（每次开始工作前都要执行）
conda activate cs336

# 安装核心包
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install numpy scipy matplotlib
pip install jupyter notebook ipython
pip install transformers datasets tokenizers
pip install einops  # CS336 大量使用的张量操作库
```

### 1.3 验证安装

```python
# 运行这段代码，全部不报错说明环境正常
import torch
import numpy as np
import transformers

print(f"PyTorch版本: {torch.__version__}")
print(f"NumPy版本: {np.__version__}")
print(f"CUDA可用: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"GPU: {torch.cuda.get_device_name(0)}")
```

---

## 2. Python 核心技能

### 2.1 CS336 最常用的 Python 特性

CS336 的代码大量使用这些 Python 特性，务必掌握：

#### 列表推导式（List Comprehension）
```python
# 普通写法
squares = []
for i in range(10):
    squares.append(i ** 2)

# Pythonic写法（CS336风格）
squares = [i ** 2 for i in range(10)]

# 带条件的列表推导
even_squares = [i ** 2 for i in range(10) if i % 2 == 0]
```

#### 生成器（Generator）—— 处理大数据时节省内存
```python
# 读取大型文本文件，逐行处理（不一次性加载到内存）
def read_large_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            yield line.strip()

# 用法
for line in read_large_file('huge_dataset.txt'):
    process(line)
```

#### dataclass —— CS336 配置管理的标准写法
```python
from dataclasses import dataclass

@dataclass
class ModelConfig:
    vocab_size: int = 50257
    d_model: int = 768
    num_heads: int = 12
    num_layers: int = 12
    d_ff: int = 3072
    max_seq_len: int = 1024
    dropout: float = 0.1

config = ModelConfig(d_model=1024, num_heads=16)
print(config.d_model)  # 1024
```

#### typing —— 类型注解（让代码更可读）
```python
from typing import Optional, List, Tuple
import torch

def attention(
    query: torch.Tensor,           # shape: (batch, seq_len, d_model)
    key: torch.Tensor,             # shape: (batch, seq_len, d_model)
    value: torch.Tensor,           # shape: (batch, seq_len, d_model)
    mask: Optional[torch.Tensor] = None,
) -> torch.Tensor:                 # shape: (batch, seq_len, d_model)
    ...
```

### 2.2 面向对象编程（OOP）

CS336 的所有模型都是基于 `nn.Module` 的类，理解继承和 `super()` 非常重要：

```python
class Animal:
    def __init__(self, name: str):
        self.name = name
    
    def speak(self) -> str:
        raise NotImplementedError

class Dog(Animal):
    def __init__(self, name: str, breed: str):
        super().__init__(name)  # 调用父类的 __init__
        self.breed = breed
    
    def speak(self) -> str:
        return f"{self.name} says: Woof!"

dog = Dog("Rex", "Labrador")
print(dog.speak())  # Rex says: Woof!
```

---

## 3. NumPy 矩阵运算

**为什么要学 NumPy？** 深度学习的核心是矩阵运算，NumPy 是 Python 中做矩阵运算的标准库，PyTorch 的 API 设计与 NumPy 几乎相同。

### 3.1 创建数组

```python
import numpy as np

# 创建数组
a = np.array([1, 2, 3, 4, 5])          # 1D数组
b = np.array([[1, 2, 3], [4, 5, 6]])   # 2D矩阵（shape: 2×3）

# 特殊数组
zeros = np.zeros((3, 4))      # 全0矩阵
ones = np.ones((3, 4))        # 全1矩阵
eye = np.eye(3)               # 单位矩阵
rand = np.random.randn(3, 4)  # 标准正态分布随机矩阵

print(b.shape)   # (2, 3) — 形状
print(b.dtype)   # int64 — 数据类型
print(b.ndim)    # 2 — 维度数
```

### 3.2 矩阵乘法（最重要！）

```python
A = np.random.randn(3, 4)   # 3×4 矩阵
B = np.random.randn(4, 5)   # 4×5 矩阵

# 矩阵乘法（结果是 3×5）
C = A @ B                    # Python 3.5+ 的 @ 运算符
C = np.matmul(A, B)          # 等价写法
C = np.dot(A, B)             # 也等价（对2D数组）

print(C.shape)  # (3, 5)
```

> **💡 理解矩阵乘法：** 这是整个 Transformer 的基础。Q·K^T 计算注意力分数，就是矩阵乘法。

### 3.3 广播机制（Broadcasting）

```python
# 广播：不同形状的数组做运算时，自动扩展
a = np.array([[1, 2, 3],
              [4, 5, 6]])    # shape: (2, 3)
b = np.array([10, 20, 30])  # shape: (3,)

# b 会被"广播"成 (2, 3)，相当于 [[10,20,30],[10,20,30]]
result = a + b
print(result)
# [[11 22 33]
#  [14 25 36]]
```

### 3.4 重要操作：reshape 和 transpose

```python
a = np.arange(24)          # [0, 1, 2, ..., 23]

# reshape：改变形状
b = a.reshape(4, 6)        # 4×6 矩阵
c = a.reshape(2, 3, 4)     # 三维张量

# transpose：转置
d = np.array([[1, 2, 3],
              [4, 5, 6]])  # shape: (2, 3)
e = d.T                    # shape: (3, 2)
```

---

## 4. 实战练习

### 练习 1：手动实现矩阵乘法验证
```python
import numpy as np

def manual_matmul(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """
    不使用 np.matmul，手动实现矩阵乘法
    A: shape (m, k)
    B: shape (k, n)
    返回: shape (m, n)
    """
    m, k = A.shape
    k2, n = B.shape
    assert k == k2, "维度不匹配"
    
    C = np.zeros((m, n))
    for i in range(m):
        for j in range(n):
            for p in range(k):
                C[i, j] += A[i, p] * B[p, j]
    return C

# 验证
A = np.random.randn(3, 4)
B = np.random.randn(4, 5)
C_manual = manual_matmul(A, B)
C_numpy = A @ B
print("结果匹配:", np.allclose(C_manual, C_numpy))  # True
```

### 练习 2：实现 Softmax（后面会大量用到）
```python
def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    """
    Softmax 函数：将一组数转换为概率分布（和为1，各元素在0到1之间）
    数学公式：softmax(x_i) = exp(x_i) / sum(exp(x_j))
    """
    # 减去最大值防止数值溢出（数学上等价，但数值更稳定）
    x_max = np.max(x, axis=axis, keepdims=True)
    exp_x = np.exp(x - x_max)
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)

# 测试
logits = np.array([2.0, 1.0, 0.1])
probs = softmax(logits)
print(probs)         # [0.659, 0.242, 0.099]
print(probs.sum())   # 1.0
```

---

## 5. 学习资源

| 资源 | 链接 | 说明 |
|------|------|------|
| Python 官方教程 | https://docs.python.org/zh-cn/3/tutorial/ | 官方中文文档 |
| NumPy 快速入门 | https://numpy.org/doc/stable/user/quickstart.html | 官方教程 |
| CS231n Python+NumPy 教程 | https://cs231n.github.io/python-numpy-tutorial/ | 斯坦福 CS231n 的配套教程，非常好 |
| 《流畅的Python》 | 豆瓣搜索 | Python 进阶必读书 |

---

## ✅ 本章检查清单

学完本章后，你应该能够：
- [ ] 用 conda 创建和管理虚拟环境
- [ ] 用 NumPy 做基本的矩阵运算（加减乘、转置、reshape）
- [ ] 理解并使用 Python 列表推导式、生成器、dataclass
- [ ] 手写 softmax 函数并理解数值稳定性问题

**→ 下一章：[线性代数与微积分速成](../02_线性代数与微积分速成/README.md)**
