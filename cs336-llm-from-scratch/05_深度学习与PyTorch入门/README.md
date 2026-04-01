# 第05章：深度学习与PyTorch入门

> **本章目标：** 熟练使用 PyTorch，尤其是 CS336 大量使用的 einops、低级张量操作等技巧。

---

## 1. PyTorch 核心概念

### 1.1 Tensor（张量）

```python
import torch

# 创建张量
x = torch.tensor([[1.0, 2.0], [3.0, 4.0]])  # 指定值
x = torch.zeros(3, 4)                         # 全0
x = torch.randn(3, 4)                         # 标准正态分布随机
x = torch.arange(10).reshape(2, 5)           # 0-9 排列成 2×5

# 张量属性
print(x.shape)    # torch.Size([2, 5])
print(x.dtype)    # torch.float32
print(x.device)   # cpu 或 cuda:0
```

### 1.2 自动微分

```python
# requires_grad=True 告诉 PyTorch 需要计算这个张量的梯度
x = torch.tensor([2.0, 3.0], requires_grad=True)
y = (x ** 2).sum()  # y = x[0]² + x[1]² = 4 + 9 = 13

y.backward()         # 反向传播
print(x.grad)        # tensor([4., 6.]) = [2×2, 2×3]
```

### 1.3 nn.Module（模型的基础类）

所有 CS336 的模型都继承自 `nn.Module`：

```python
import torch.nn as nn

class SimpleLinear(nn.Module):
    def __init__(self, in_features, out_features):
        super().__init__()
        # nn.Parameter：告诉 PyTorch 这是需要学习的参数
        self.weight = nn.Parameter(torch.randn(in_features, out_features))
        self.bias = nn.Parameter(torch.zeros(out_features))
    
    def forward(self, x):
        return x @ self.weight + self.bias

model = SimpleLinear(10, 5)
print(sum(p.numel() for p in model.parameters()))  # 10×5 + 5 = 55 个参数
```

---

## 2. CS336 重点：einops

`einops` 是 CS336 课程大量使用的张量重排库，语法清晰，远比 `reshape`/`permute` 可读：

```python
from einops import rearrange, repeat, reduce
import torch

x = torch.randn(2, 8, 64)  # (batch=2, seq_len=8, d_model=64)

# ---- rearrange：重排维度和形状 ----

# 等价于 x.transpose(1, 2)
y = rearrange(x, 'b s d -> b d s')

# 把最后一维分成两半（多头注意力中用到）
# d_model=64, num_heads=8, head_dim=8
y = rearrange(x, 'b s (h d) -> b h s d', h=8)

# 合并前两维（展平 batch 和 seq_len）
y = rearrange(x, 'b s d -> (b s) d')

# ---- repeat：复制/扩展 ----
mask = torch.ones(8, 8)  # (seq_len, seq_len)
# 扩展为 (batch, num_heads, seq_len, seq_len)
mask_expanded = repeat(mask, 's1 s2 -> b h s1 s2', b=2, h=8)

# ---- reduce：带归约的操作 ----
# 对 seq_len 维度取平均（池化）
pooled = reduce(x, 'b s d -> b d', 'mean')
```

---

## 3. 重要的 PyTorch 操作

### 3.1 masked_fill —— Attention 中的关键操作

```python
# 创建因果掩码并应用
scores = torch.randn(2, 4, 4)  # (batch, seq_len, seq_len)
mask = torch.tril(torch.ones(4, 4)).bool()  # 下三角矩阵

# 把掩码为 False 的位置填充为 -inf
scores = scores.masked_fill(~mask, float('-inf'))
```

### 3.2 view vs reshape vs contiguous

```python
x = torch.randn(2, 3, 4)

# view：要求内存连续，改变形状
x_view = x.view(2, 12)  # 可以

# transpose 后内存不连续，需要先 contiguous
x_t = x.transpose(1, 2)   # (2, 4, 3)，内存不连续
x_t = x_t.contiguous()    # 重新整理内存
x_t = x_t.view(2, 12)     # 现在可以 view
```

### 3.3 torch.no_grad —— 推理时不计算梯度

```python
model.eval()
with torch.no_grad():  # 不需要梯度，节省内存和计算
    output = model(input_ids)
```

---

## 4. 混合精度训练（AMP）

CS336 实际训练中会用到：

```python
from torch.cuda.amp import autocast, GradScaler

scaler = GradScaler()  # 防止 fp16 下梯度下溢

for batch in dataloader:
    optimizer.zero_grad()
    
    with autocast():  # 在 fp16 下运行前向传播（更快，更省显存）
        loss = model(batch)
    
    # 用 scaler 做反向传播（自动处理数值稳定性）
    scaler.scale(loss).backward()
    scaler.step(optimizer)
    scaler.update()
```

---

## 5. 常用调试技巧

```python
# 检查 NaN/Inf（训练不稳定时必用）
assert not torch.isnan(loss), "Loss is NaN!"
assert not torch.isinf(loss), "Loss is Inf!"

# 检查梯度范数（判断梯度消失/爆炸）
total_norm = 0
for p in model.parameters():
    if p.grad is not None:
        total_norm += p.grad.data.norm(2) ** 2
total_norm = total_norm ** 0.5
print(f"梯度范数: {total_norm:.4f}")
# 如果持续 > 10，可能梯度爆炸；如果接近 0，可能梯度消失

# 打印张量形状（调试 shape 不匹配）
def shape_check(*tensors):
    for i, t in enumerate(tensors):
        print(f"张量{i}: shape={t.shape}, dtype={t.dtype}, device={t.device}")
```

---

## 面试题

**Q：PyTorch 的 `.detach()` 和 `torch.no_grad()` 有什么区别？**

A：
- `.detach()`：创建一个与计算图断开的新张量，该张量本身不再追踪梯度
- `torch.no_grad()`：上下文管理器，在该作用域内所有操作都不会建立计算图（更省内存）
- 实际使用：推理时用 `no_grad()`；需要把某部分输出作为常量（如 target）时用 `detach()`

**→ 下一章：[Transformer架构深度解析](../06_Transformer架构深度解析/README.md)**
