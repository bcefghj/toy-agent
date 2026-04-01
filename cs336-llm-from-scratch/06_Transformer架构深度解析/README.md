# 第06章：Transformer架构深度解析

> **本章目标：** 理解 Transformer 的每一个组件，能够从头复现，并能向面试官清晰讲解。

---

## 🎯 学完本章你能做什么？

- [ ] 画出 Transformer 的完整架构图并解释每个组件
- [ ] 理解 Self-Attention 的数学原理
- [ ] 解释 RoPE、RMSNorm、SwiGLU、GQA 等现代改进
- [ ] 能回答面试中关于 Transformer 的所有问题

---

## 1. Transformer 的诞生背景

### 为什么需要 Transformer？

在 Transformer 之前，处理序列数据（文本）主要用 **RNN（循环神经网络）**：

```
RNN 的问题：
[词1] → [词2] → [词3] → ... → [词100]
  ↑       ↑       ↑               ↑
必须依次处理，无法并行！
而且长距离依赖会"遗忘"（梯度消失问题）
```

**Transformer 的革命性思想：**

> 让每个词直接"看到"序列中的所有其他词，同时并行处理！

这就是 **Attention（注意力机制）** 的核心思想。

---

## 2. Self-Attention：Transformer 的心脏

### 2.1 直觉理解

假设你在翻译句子 "The animal didn't cross the street because **it** was too tired."

"it" 指的是 animal 还是 street？人类能轻松判断，因为我们会把 "it" 和所有其他词对比，发现 "animal" 更相关。

**Self-Attention 就是让模型做同样的事：对于每个词，计算它和其他所有词的"相关度"，然后加权求和。**

### 2.2 QKV 机制

Attention 机制用三个矩阵来表示：

- **Q（Query，查询）**："我想找什么？"
- **K（Key，键）**："我有什么？"
- **V（Value，值）**："我的实际内容是什么？"

类比搜索引擎：
- Q = 你输入的搜索词
- K = 每个网页的标题/标签
- V = 每个网页的实际内容
- Attention = 根据搜索词和标题的匹配程度，加权混合各网页内容

### 2.3 数学公式

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right) V$$

**逐步分解：**

```python
import torch
import torch.nn.functional as F
import math

def scaled_dot_product_attention(
    Q: torch.Tensor,  # (batch, seq_len, d_k)
    K: torch.Tensor,  # (batch, seq_len, d_k)
    V: torch.Tensor,  # (batch, seq_len, d_v)
    mask: torch.Tensor = None,
) -> torch.Tensor:
    
    d_k = Q.shape[-1]
    
    # Step 1: 计算注意力分数（Q 和 K 的点积）
    # scores shape: (batch, seq_len, seq_len)
    scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(d_k)
    # 除以 sqrt(d_k) 的原因：防止点积值太大导致 softmax 梯度消失
    
    # Step 2: 应用因果掩码（让模型只能看到之前的词，不能"偷看"未来）
    if mask is not None:
        scores = scores.masked_fill(mask == 0, float('-inf'))
    
    # Step 3: Softmax 转换为概率（注意力权重）
    attention_weights = F.softmax(scores, dim=-1)
    
    # Step 4: 加权求和 V
    output = torch.matmul(attention_weights, V)
    
    return output, attention_weights
```

> **💡 为什么要除以 √d_k？**
> 
> 当 d_k 很大时，Q·K^T 的点积值会很大，导致 softmax 的梯度趋近于 0（梯度消失）。
> 除以 √d_k 可以将点积的方差控制在 1 左右，保持训练稳定性。

### 2.4 因果掩码（Causal Mask）

语言模型在训练时，不能让第 i 个位置看到第 j>i 个位置（否则就是"作弊"——直接看答案）。

```python
def create_causal_mask(seq_len: int) -> torch.Tensor:
    """
    创建下三角掩码，使每个位置只能看到自己和之前的位置
    """
    # 下三角矩阵（包含对角线）
    mask = torch.tril(torch.ones(seq_len, seq_len))
    return mask

# 对于长度为4的序列，掩码长这样：
# [[1, 0, 0, 0],  ← 位置0只能看自己
#  [1, 1, 0, 0],  ← 位置1能看0和1
#  [1, 1, 1, 0],  ← 位置2能看0,1,2
#  [1, 1, 1, 1]]  ← 位置3能看所有
```

---

## 3. Multi-Head Attention（多头注意力）

### 3.1 为什么需要多头？

单头 attention 每次只能"关注"一种模式（比如语法关系）。多头让模型同时关注多种模式：
- 第1头：关注句法依赖
- 第2头：关注语义相似性
- 第3头：关注位置关系
- ...

### 3.2 代码实现

```python
import torch
import torch.nn as nn
import math

class MultiHeadAttention(nn.Module):
    def __init__(self, d_model: int, num_heads: int):
        super().__init__()
        assert d_model % num_heads == 0
        
        self.d_model = d_model
        self.num_heads = num_heads
        self.d_k = d_model // num_heads  # 每个头的维度
        
        # QKV 的线性投影（合并成一个矩阵更高效）
        self.W_q = nn.Linear(d_model, d_model, bias=False)
        self.W_k = nn.Linear(d_model, d_model, bias=False)
        self.W_v = nn.Linear(d_model, d_model, bias=False)
        self.W_o = nn.Linear(d_model, d_model, bias=False)  # 输出投影
    
    def forward(
        self, 
        x: torch.Tensor,           # (batch, seq_len, d_model)
        mask: torch.Tensor = None,
    ) -> torch.Tensor:
        
        batch_size, seq_len, _ = x.shape
        
        # 1. 线性投影
        Q = self.W_q(x)  # (batch, seq_len, d_model)
        K = self.W_k(x)
        V = self.W_v(x)
        
        # 2. 分割成多头
        # (batch, seq_len, d_model) → (batch, num_heads, seq_len, d_k)
        Q = Q.view(batch_size, seq_len, self.num_heads, self.d_k).transpose(1, 2)
        K = K.view(batch_size, seq_len, self.num_heads, self.d_k).transpose(1, 2)
        V = V.view(batch_size, seq_len, self.num_heads, self.d_k).transpose(1, 2)
        
        # 3. 每个头独立计算 attention
        scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.d_k)
        if mask is not None:
            scores = scores.masked_fill(mask == 0, float('-inf'))
        attn_weights = torch.softmax(scores, dim=-1)
        attn_output = torch.matmul(attn_weights, V)
        
        # 4. 合并多头输出
        # (batch, num_heads, seq_len, d_k) → (batch, seq_len, d_model)
        attn_output = attn_output.transpose(1, 2).contiguous()
        attn_output = attn_output.view(batch_size, seq_len, self.d_model)
        
        # 5. 输出投影
        output = self.W_o(attn_output)
        return output
```

---

## 4. 现代LLM的改进技术

CS336 重点讲解的现代 LLM 与原始 Transformer 的区别：

### 4.1 RMSNorm（取代 LayerNorm）

**原始 LayerNorm：**
$$\text{LayerNorm}(x) = \frac{x - \mu}{\sigma} \cdot \gamma + \beta$$

**RMSNorm（Llama/GPT-NeoX 使用）：**
$$\text{RMSNorm}(x) = \frac{x}{\text{RMS}(x)} \cdot \gamma, \quad \text{RMS}(x) = \sqrt{\frac{1}{n}\sum x_i^2}$$

```python
class RMSNorm(nn.Module):
    def __init__(self, d_model: int, eps: float = 1e-8):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(d_model))  # 可学习缩放参数
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        rms = torch.sqrt(torch.mean(x ** 2, dim=-1, keepdim=True) + self.eps)
        return (x / rms) * self.weight
```

**为什么 RMSNorm 更好？** 去掉了均值中心化（减 μ），计算更快，实践中效果相当。

### 4.2 RoPE（旋转位置编码）

**问题：** 原始 Transformer 用绝对位置编码（位置0用向量A，位置1用向量B...），这种方式在长序列上泛化性差。

**RoPE 的思想：** 不直接给位置加一个向量，而是对 Q 和 K 做旋转变换。旋转角度与位置相关，使得 Q_m · K_n 的点积自然包含相对位置信息 (m-n)。

```python
def apply_rope(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
    """
    对张量 x 应用旋转位置编码
    x: (batch, num_heads, seq_len, head_dim)
    """
    # 将 head_dim 分成两半，分别做旋转
    x1, x2 = x[..., ::2], x[..., 1::2]  # 偶数维度和奇数维度
    rotated = torch.stack([-x2, x1], dim=-1).flatten(-2)
    return x * cos + rotated * sin
```

**为什么 RoPE 好？** 能自然外推到比训练时更长的序列（长文本能力更强）。

### 4.3 SwiGLU（取代 FFN 中的 ReLU）

原始 FFN：
```python
FFN(x) = ReLU(xW1 + b1)W2 + b2
```

SwiGLU（Llama/PaLM 使用）：
```python
FFN(x) = (SiLU(xW1) ⊙ xW3) W2
# SiLU(x) = x * sigmoid(x)
# ⊙ 表示逐元素乘法（Gating机制）
```

```python
class SwiGLUFFN(nn.Module):
    def __init__(self, d_model: int, d_ff: int):
        super().__init__()
        self.W1 = nn.Linear(d_model, d_ff, bias=False)
        self.W2 = nn.Linear(d_ff, d_model, bias=False)
        self.W3 = nn.Linear(d_model, d_ff, bias=False)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.W2(F.silu(self.W1(x)) * self.W3(x))
```

### 4.4 GQA（分组查询注意力）

**问题：** 标准 MHA 中，每个头都有独立的 Q、K、V，K 和 V 的缓存（KV Cache）在推理时占用大量内存。

**GQA 的思想：** 让多个 Query 头共享同一组 K 和 V 头，减少 KV Cache 大小。

```
MHA（多头注意力）:  Q1 K1 V1 | Q2 K2 V2 | Q3 K3 V3 | Q4 K4 V4
GQA（分组查询注意力）: Q1 Q2 K1 V1 | Q3 Q4 K2 V2
MQA（多查询注意力）: Q1 Q2 Q3 Q4 K1 V1  ← GQA的极端情况
```

---

## 5. 完整 Transformer Block

```python
class TransformerBlock(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.attn = MultiHeadAttention(config.d_model, config.num_heads)
        self.ffn = SwiGLUFFN(config.d_model, config.d_ff)
        self.norm1 = RMSNorm(config.d_model)
        self.norm2 = RMSNorm(config.d_model)
    
    def forward(self, x: torch.Tensor, mask=None) -> torch.Tensor:
        # Pre-norm 架构（与原始论文的 Post-norm 不同）
        # 残差连接保证梯度畅通
        x = x + self.attn(self.norm1(x), mask)  # 注意力子层
        x = x + self.ffn(self.norm2(x))          # FFN 子层
        return x
```

**Pre-norm vs Post-norm：**
- 原始论文用 Post-norm（LayerNorm 在残差之后）
- 现代 LLM 用 Pre-norm（LayerNorm 在残差之前）
- Pre-norm 训练更稳定，尤其在深层网络中

---

## 6. 面试高频题

### Q1：Self-attention 的时间和空间复杂度是多少？

**答：**
- 时间复杂度：O(n² · d)，其中 n 是序列长度，d 是模型维度
- 空间复杂度：O(n²)，需要存储 n×n 的注意力矩阵

这就是为什么处理长文本时 Transformer 很慢很费内存——注意力矩阵随序列长度**平方增长**。Flash Attention 正是为了解决这个问题（见第09章）。

### Q2：为什么 attention scores 要除以 √d_k？

**答：** 当 d_k 较大时，Q·K^T 的点积值的方差会随 d_k 线性增大（数学上可以证明，如果 Q 和 K 的各元素独立同分布，均值为0，方差为1，那么点积的方差为 d_k）。除以 √d_k 将方差归一化到 1，防止 softmax 进入梯度饱和区（当输入值极大时，softmax 输出接近 one-hot，梯度趋于 0）。

### Q3：Multi-head attention 相比 single-head 有什么优势？

**答：** 多头注意力让模型在不同的"表示子空间"中同时关注不同类型的信息。例如，一个头可能学习关注近距离的词法依赖，另一个头可能关注远距离的语义关系，还有头可能关注位置信息。这种多样性有助于模型学习更丰富的表示。

### Q4：解释 Transformer 中的残差连接的作用

**答：** 残差连接 x = x + F(x) 有两个主要作用：
1. **缓解梯度消失**：梯度可以直接通过跳跃连接传播到更早的层，不需要经过所有中间层
2. **保留原始信息**：即使某些子层学不到有用信息，至少原始输入 x 能传递下去

### Q5：Pre-norm 和 Post-norm 的区别？

**答：**
- **Post-norm**（原始论文）：残差之后做 LayerNorm。训练初期容易不稳定，但收敛后性能好。
- **Pre-norm**（现代LLM）：子层计算前做 LayerNorm。训练更稳定，可以不用 warmup，但理论上上限略低。
- 现代大模型（Llama、GPT等）几乎都用 Pre-norm + RMSNorm。

### Q6：RoPE 相比绝对位置编码有什么优势？

**答：** RoPE（旋转位置编码）通过旋转变换将位置信息编码为相对位置信息，使得 Q_m · K_n 的点积只依赖于相对位置差 (m-n)。主要优势：
1. 更好的外推能力：可以处理比训练时更长的序列
2. 更好的相对位置建模：模型自然地学习到词间相对位置关系
3. 不增加额外参数

---

## ✅ 本章检查清单

- [ ] 能从头推导 Attention 公式并解释每一步
- [ ] 能手写 Multi-Head Attention 的代码
- [ ] 理解 RMSNorm、RoPE、SwiGLU、GQA 的动机和实现
- [ ] 能回答本章所有面试题

**→ 下一章：[分词器BPE从零实现](../07_分词器BPE从零实现/README.md)**
