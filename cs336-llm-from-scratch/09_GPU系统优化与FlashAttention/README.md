# 第09章：GPU系统优化与Flash Attention

> **本章目标：** 理解GPU的工作原理，掌握Flash Attention的核心思想，这是CS336作业2的核心内容。

---

## 1. GPU 架构基础

### 1.1 为什么深度学习用 GPU？

CPU 有少量但强大的核心（4-64核），擅长复杂的串行任务。  
GPU 有大量简单的核心（数千个），擅长大规模并行计算（矩阵乘法！）。

```
矩阵乘法：C = A × B
C的每个元素可以独立计算 → 天然并行
GPU可以同时计算所有元素 → 快几十到数百倍
```

### 1.2 GPU 内存层次（理解 Flash Attention 的关键）

```
GPU 内存层次（从慢到快，从大到小）：
┌─────────────────────────────────┐
│  HBM（主显存）                    │
│  容量：40-80GB                   │  ← 大，慢
│  带宽：~2 TB/s                   │
├─────────────────────────────────┤
│  L2 Cache                        │
│  容量：~40MB                     │
│  带宽：~10 TB/s                  │
├─────────────────────────────────┤
│  L1 Cache / Shared Memory (SRAM) │
│  容量：~192KB/SM                 │  ← 小，极快
│  带宽：~19 TB/s                  │
└─────────────────────────────────┘
```

**关键洞察**：GPU 的瓶颈通常不是计算速度（FLOPS），而是**内存带宽**（数据搬运速度）。减少 HBM 读写次数是优化的核心！

### 1.3 Compute-bound vs Memory-bound

```python
# Memory-bound（内存瓶颈）：主要时间花在读写内存
# 例子：element-wise 操作（加法、ReLU）
x = torch.randn(1000, 1000)
y = x + 1  # 读 x，写 y，计算量很小

# Compute-bound（计算瓶颈）：主要时间花在算术运算
# 例子：大矩阵乘法
A = torch.randn(1000, 1000)
B = torch.randn(1000, 1000)
C = A @ B  # 大量浮点运算
```

**Naive Attention 是 Memory-bound 的**！需要从 HBM 读写 O(n²) 大小的注意力矩阵。

---

## 2. Naive Attention 的性能瓶颈

```python
def naive_attention(Q, K, V, mask=None):
    """
    标准注意力实现（性能差）
    """
    # 步骤1：Q @ K^T  → 写入 HBM，大小 O(n²)
    scores = Q @ K.transpose(-2, -1) / math.sqrt(Q.shape[-1])
    
    # 步骤2：读出 scores，做 softmax，再写回 HBM  → 又一次 O(n²) HBM 访问
    if mask is not None:
        scores = scores.masked_fill(mask == 0, float('-inf'))
    attn_weights = F.softmax(scores, dim=-1)
    
    # 步骤3：读 attn_weights 和 V，做矩阵乘法  → 再一次 O(n²) HBM 访问
    output = attn_weights @ V
    
    return output
# 总计：O(n²) HBM 读写，n=序列长度
```

**问题**：当 n=4096 时，注意力矩阵 = 4096 × 4096 × 4 bytes ≈ 64MB（仅一个head！）

---

## 3. Flash Attention：核心思想

**核心思想：Tiling（分块计算）**

不一次计算完整的 n×n 注意力矩阵，而是将 Q、K、V 分块，每次在 SRAM 中处理一小块，直接得到最终输出。

### 3.1 Online Softmax（分块 Softmax 的数学基础）

Softmax 需要知道所有元素才能计算（需要全局 sum），这看起来无法分块。但有技巧：

```python
def online_softmax_demo():
    """
    演示如何分块计算 softmax
    核心公式：
    softmax(x) = exp(x - max(x)) / sum(exp(x - max(x)))
    """
    x = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
    
    # 方法1：标准 softmax（需要全部数据）
    standard_result = F.softmax(x, dim=0)
    
    # 方法2：Online softmax（可以分块，流式处理）
    # 维护：当前的全局最大值 m 和累积的 sum * exp(m_old - m_new)
    m = float('-inf')  # 当前已见的最大值
    d = 0.0            # 累积的分母（考虑最大值变化的修正）
    
    # 第一块
    block1 = x[:2]  # [1.0, 2.0]
    m1 = block1.max().item()
    d1 = torch.exp(block1 - m1).sum().item()
    m, d = m1, d1
    
    # 第二块（更新 m 和 d）
    block2 = x[2:]  # [3.0, 4.0, 5.0]
    m2 = block2.max().item()
    d2 = torch.exp(block2 - m2).sum().item()
    
    # 合并两块的统计信息
    m_new = max(m, m2)
    d_new = d * math.exp(m - m_new) + d2 * math.exp(m2 - m_new)
    
    # 这个 d_new 就是完整 softmax 的分母！
    online_result = torch.exp(x - m_new) / d_new
    
    print("标准 softmax:", standard_result)
    print("Online softmax:", online_result)
    print("是否相等:", torch.allclose(standard_result, online_result))
```

### 3.2 Flash Attention 伪代码

```python
def flash_attention_pseudocode(Q, K, V, block_size=64):
    """
    Flash Attention 的核心思想（伪代码，真实实现需要用 Triton/CUDA）
    
    Q: (seq_len, d_k)
    K: (seq_len, d_k)  
    V: (seq_len, d_v)
    """
    seq_len, d_k = Q.shape
    O = torch.zeros_like(Q)  # 输出
    
    # 将 Q 分块
    for i in range(0, seq_len, block_size):
        Q_block = Q[i:i+block_size]   # 加载到 SRAM
        
        # 维护 online softmax 的状态
        m_i = torch.full((block_size,), float('-inf'))  # 每行最大值
        l_i = torch.zeros(block_size)                   # 归一化因子
        O_i = torch.zeros(block_size, Q.shape[-1])      # 输出累积
        
        # 遍历 K, V 的所有块
        for j in range(0, seq_len, block_size):
            K_block = K[j:j+block_size]  # 加载到 SRAM
            V_block = V[j:j+block_size]  # 加载到 SRAM
            
            # 在 SRAM 中计算这一小块的注意力
            S_ij = Q_block @ K_block.T / math.sqrt(d_k)  # (block, block)
            
            # Online softmax 更新
            m_ij = S_ij.max(dim=-1).values
            m_new = torch.maximum(m_i, m_ij)
            
            P_ij = torch.exp(S_ij - m_new.unsqueeze(-1))
            l_i = torch.exp(m_i - m_new) * l_i + P_ij.sum(dim=-1)
            
            O_i = torch.diag(torch.exp(m_i - m_new)) @ O_i + P_ij @ V_block
            m_i = m_new
        
        # 归一化输出
        O[i:i+block_size] = torch.diag(1 / l_i) @ O_i
        # 注意：只在最后写回 HBM！整个过程 HBM 写入量 O(n)
    
    return O
```

### 3.3 Flash Attention 的复杂度改进

| | Naive Attention | Flash Attention |
|--|-----------------|-----------------|
| HBM 读写量 | O(n²) | O(n) |
| 显存占用 | O(n²) | O(n) |
| 计算量 | O(n²·d) | O(n²·d)（相同） |
| 实际速度 | memory-bound | 接近 compute-bound |

---

## 4. Triton 实现

CS336 作业2要求用 Triton 实现 Flash Attention。Triton 是 OpenAI 开发的 GPU 编程语言，比 CUDA 更高级，但比 PyTorch 更底层。

```python
import triton
import triton.language as tl

@triton.jit
def flash_attention_fwd_kernel(
    Q_ptr, K_ptr, V_ptr, Out_ptr,
    stride_qb, stride_qh, stride_qm, stride_qk,
    # ... 其他参数
    BLOCK_M: tl.constexpr,
    BLOCK_N: tl.constexpr,
    BLOCK_K: tl.constexpr,
):
    """
    Flash Attention 前向传播的 Triton kernel
    每个程序处理输出矩阵的一个 BLOCK_M × d_v 块
    """
    # 获取当前程序处理的块索引
    start_m = tl.program_id(0)
    
    # 加载 Q 块到 SRAM
    offs_m = start_m * BLOCK_M + tl.arange(0, BLOCK_M)
    offs_k = tl.arange(0, BLOCK_K)
    q = tl.load(Q_ptr + offs_m[:, None] * stride_qm + offs_k[None, :] * stride_qk)
    
    # 初始化 online softmax 状态
    m_i = tl.zeros([BLOCK_M], dtype=tl.float32) - float('inf')
    l_i = tl.zeros([BLOCK_M], dtype=tl.float32)
    acc = tl.zeros([BLOCK_M, BLOCK_K], dtype=tl.float32)
    
    # 遍历 K、V 块
    for start_n in range(0, tl.cdiv(seq_len, BLOCK_N)):
        # 加载 K、V 块
        k = tl.load(K_ptr + ...)
        v = tl.load(V_ptr + ...)
        
        # 计算 QK^T
        qk = tl.dot(q, tl.trans(k))
        
        # Online softmax 更新
        m_ij = tl.max(qk, 1)
        p = tl.exp(qk - m_ij[:, None])
        l_ij = tl.sum(p, 1)
        
        m_i_new = tl.maximum(m_i, m_ij)
        alpha = tl.exp(m_i - m_i_new)
        beta = tl.exp(m_ij - m_i_new)
        
        l_i_new = alpha * l_i + beta * l_ij
        p_scale = beta / l_i_new
        acc_scale = alpha * l_i / l_i_new
        
        acc = acc * acc_scale[:, None] + tl.dot(p * p_scale[:, None], v)
        m_i = m_i_new
        l_i = l_i_new
    
    # 写回 HBM
    tl.store(Out_ptr + ..., acc)
```

---

## 5. 面试题

**Q：Flash Attention 的核心创新是什么？**

A：通过**IO感知的分块计算（IO-aware tiling）**，避免将 O(n²) 的注意力矩阵读写到 HBM。利用 online softmax 算法，在 GPU 的 SRAM（快速但小的片上内存）中完成所有计算，只在最后写出 O(n) 大小的输出。使注意力计算从 memory-bound 变为 compute-bound，速度提升 2-4×，显存从 O(n²) 降至 O(n)。

**Q：Flash Attention 反向传播如何不存注意力矩阵？**

A：前向传播只保存 softmax 的 logsumexp（LSE）值，大小 O(n)。反向传播时，利用 LSE 重新计算注意力权重（re-materialization），以额外的计算换取 O(n²) 的显存节省。这是以算力换内存的典型设计。

**→ 下一章：[分布式训练与并行策略](../10_分布式训练与并行策略/README.md)**
