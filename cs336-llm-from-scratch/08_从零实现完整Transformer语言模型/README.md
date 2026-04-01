# 第08章：从零实现完整Transformer语言模型

> **本章目标：** 这是 CS336 作业1的核心。从零实现可以训练的 GPT 风格语言模型，包括模型架构、优化器、训练循环。

> ⭐ **这是整个课程最重要的章节，是简历项目的核心！**

---

## 🎯 学完本章你能做什么？

- [ ] 实现完整的 GPT 风格 Transformer 解码器
- [ ] 实现 AdamW 优化器（不使用 torch.optim）
- [ ] 实现训练循环，在 TinyStories 数据集上训练模型
- [ ] 实现文本生成（temperature/top-k/top-p 采样）
- [ ] 理解并能解释所有训练超参数的作用

---

## 1. 完整模型架构

### 1.1 整体结构

```
输入文本: "To be or"
         ↓
[分词器] → token IDs: [1868, 307, 393]
         ↓
[Embedding层] → 向量表示
         ↓
[Transformer Block 1]
[Transformer Block 2]
...
[Transformer Block N]
         ↓
[RMSNorm]
         ↓
[输出投影] → logits (vocab_size 维)
         ↓
[Softmax] → 下一个词的概率分布
输出: "not" (概率最高的词)
```

### 1.2 完整代码实现

```python
import torch
import torch.nn as nn
import torch.nn.functional as F
import math
from dataclasses import dataclass
from typing import Optional

@dataclass
class GPTConfig:
    """模型超参数配置"""
    vocab_size: int = 32000      # 词表大小
    context_length: int = 1024   # 最大上下文长度
    d_model: int = 768           # 模型维度
    num_layers: int = 12         # Transformer 层数
    num_heads: int = 12          # 注意力头数
    d_ff: int = 3072             # FFN 中间层维度（通常 4 × d_model）
    dropout: float = 0.0         # Dropout 比例（推理时为0）
    
    # CS336 使用现代架构改进
    use_rmsnorm: bool = True     # 使用 RMSNorm 代替 LayerNorm
    use_swiglu: bool = True      # 使用 SwiGLU 代替 ReLU FFN
    use_rope: bool = True        # 使用 RoPE 位置编码


class RMSNorm(nn.Module):
    def __init__(self, d_model: int, eps: float = 1e-8):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(d_model))
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        rms = torch.sqrt(torch.mean(x.float() ** 2, dim=-1, keepdim=True) + self.eps)
        return (x / rms).to(x.dtype) * self.weight


def precompute_freqs_cis(dim: int, max_seq_len: int, theta: float = 10000.0) -> torch.Tensor:
    """预计算 RoPE 的旋转频率"""
    freqs = 1.0 / (theta ** (torch.arange(0, dim, 2).float() / dim))
    t = torch.arange(max_seq_len, dtype=torch.float32)
    freqs = torch.outer(t, freqs)
    # 返回 cos 和 sin，shape: (max_seq_len, dim/2)
    return torch.cos(freqs), torch.sin(freqs)


def apply_rope(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
    """应用旋转位置编码"""
    seq_len = x.shape[-2]
    cos = cos[:seq_len].unsqueeze(0).unsqueeze(0)  # (1, 1, seq_len, dim/2)
    sin = sin[:seq_len].unsqueeze(0).unsqueeze(0)
    
    x1 = x[..., ::2]   # 偶数维度
    x2 = x[..., 1::2]  # 奇数维度
    
    rotated_x1 = x1 * cos - x2 * sin
    rotated_x2 = x1 * sin + x2 * cos
    
    # 交错合并偶数和奇数维度
    result = torch.stack([rotated_x1, rotated_x2], dim=-1)
    return result.flatten(-2)


class MultiHeadSelfAttention(nn.Module):
    def __init__(self, config: GPTConfig):
        super().__init__()
        assert config.d_model % config.num_heads == 0
        
        self.num_heads = config.num_heads
        self.d_model = config.d_model
        self.d_k = config.d_model // config.num_heads
        self.use_rope = config.use_rope
        
        # 注意：CS336 要求不使用 bias
        self.W_qkv = nn.Linear(config.d_model, 3 * config.d_model, bias=False)
        self.W_o = nn.Linear(config.d_model, config.d_model, bias=False)
        self.dropout = nn.Dropout(config.dropout)
        
        # 注册因果掩码（不是模型参数，但需要跟随设备移动）
        self.register_buffer(
            'causal_mask',
            torch.tril(torch.ones(config.context_length, config.context_length))
            .view(1, 1, config.context_length, config.context_length)
        )
    
    def forward(
        self,
        x: torch.Tensor,                    # (batch, seq_len, d_model)
        cos: Optional[torch.Tensor] = None, # RoPE cos
        sin: Optional[torch.Tensor] = None, # RoPE sin
    ) -> torch.Tensor:
        
        B, T, C = x.shape
        
        # 一次性计算 Q、K、V
        qkv = self.W_qkv(x)
        Q, K, V = qkv.split(self.d_model, dim=2)
        
        # reshape 为多头格式: (B, num_heads, T, d_k)
        Q = Q.view(B, T, self.num_heads, self.d_k).transpose(1, 2)
        K = K.view(B, T, self.num_heads, self.d_k).transpose(1, 2)
        V = V.view(B, T, self.num_heads, self.d_k).transpose(1, 2)
        
        # 应用 RoPE
        if self.use_rope and cos is not None:
            Q = apply_rope(Q, cos, sin)
            K = apply_rope(K, cos, sin)
        
        # Scaled dot-product attention
        scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.d_k)
        
        # 应用因果掩码
        mask = self.causal_mask[:, :, :T, :T]
        scores = scores.masked_fill(mask == 0, float('-inf'))
        
        attn_weights = F.softmax(scores, dim=-1)
        attn_weights = self.dropout(attn_weights)
        
        # 加权求和
        out = torch.matmul(attn_weights, V)  # (B, num_heads, T, d_k)
        out = out.transpose(1, 2).contiguous().view(B, T, C)
        
        return self.W_o(out)


class SwiGLUFFN(nn.Module):
    def __init__(self, config: GPTConfig):
        super().__init__()
        self.W1 = nn.Linear(config.d_model, config.d_ff, bias=False)
        self.W2 = nn.Linear(config.d_ff, config.d_model, bias=False)
        self.W3 = nn.Linear(config.d_model, config.d_ff, bias=False)
        self.dropout = nn.Dropout(config.dropout)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.dropout(self.W2(F.silu(self.W1(x)) * self.W3(x)))


class TransformerBlock(nn.Module):
    def __init__(self, config: GPTConfig):
        super().__init__()
        self.attn = MultiHeadSelfAttention(config)
        self.ffn = SwiGLUFFN(config)
        self.norm1 = RMSNorm(config.d_model)
        self.norm2 = RMSNorm(config.d_model)
    
    def forward(self, x: torch.Tensor, cos=None, sin=None) -> torch.Tensor:
        # Pre-norm + 残差连接
        x = x + self.attn(self.norm1(x), cos, sin)
        x = x + self.ffn(self.norm2(x))
        return x


class GPTLanguageModel(nn.Module):
    """
    CS336 作业1风格的 GPT 语言模型
    """
    
    def __init__(self, config: GPTConfig):
        super().__init__()
        self.config = config
        
        # Token Embedding
        self.token_embedding = nn.Embedding(config.vocab_size, config.d_model)
        
        # Transformer 层
        self.blocks = nn.ModuleList([
            TransformerBlock(config) for _ in range(config.num_layers)
        ])
        
        # 最终的 RMSNorm
        self.final_norm = RMSNorm(config.d_model)
        
        # 输出投影（将 d_model 维映射回 vocab_size）
        # 注意：CS336 使用 weight tying（与 embedding 共享权重）
        self.lm_head = nn.Linear(config.d_model, config.vocab_size, bias=False)
        self.lm_head.weight = self.token_embedding.weight  # 权重共享
        
        # 预计算 RoPE 频率
        if config.use_rope:
            cos, sin = precompute_freqs_cis(config.d_model // config.num_heads, config.context_length)
            self.register_buffer('rope_cos', cos)
            self.register_buffer('rope_sin', sin)
        
        # 初始化权重（重要！）
        self.apply(self._init_weights)
        
        # 打印模型参数量
        n_params = sum(p.numel() for p in self.parameters())
        print(f"模型参数量: {n_params/1e6:.1f}M")
    
    def _init_weights(self, module: nn.Module):
        """权重初始化策略（来自 GPT-2 论文）"""
        if isinstance(module, nn.Linear):
            # 正态分布初始化，标准差 0.02
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
    
    def forward(
        self,
        input_ids: torch.Tensor,           # (batch, seq_len)
        targets: Optional[torch.Tensor] = None,  # (batch, seq_len)
    ) -> Tuple[torch.Tensor, Optional[torch.Tensor]]:
        
        B, T = input_ids.shape
        assert T <= self.config.context_length, f"序列长度 {T} 超过最大长度 {self.config.context_length}"
        
        # 1. Token Embedding
        x = self.token_embedding(input_ids)  # (B, T, d_model)
        
        # 2. 获取当前序列长度的 RoPE 频率
        cos = self.rope_cos[:T] if self.config.use_rope else None
        sin = self.rope_sin[:T] if self.config.use_rope else None
        
        # 3. 经过所有 Transformer Block
        for block in self.blocks:
            x = block(x, cos, sin)
        
        # 4. 最终归一化
        x = self.final_norm(x)
        
        # 5. 输出 logits
        logits = self.lm_head(x)  # (B, T, vocab_size)
        
        # 6. 计算损失（如果提供了目标）
        loss = None
        if targets is not None:
            # 将 (B, T, vocab_size) 展平为 (B*T, vocab_size)
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)),
                targets.view(-1),
                ignore_index=-1,  # 忽略 padding token
            )
        
        return logits, loss
    
    @torch.no_grad()
    def generate(
        self,
        input_ids: torch.Tensor,   # (batch, seq_len)
        max_new_tokens: int = 100,
        temperature: float = 1.0,
        top_k: Optional[int] = None,
        top_p: Optional[float] = None,
    ) -> torch.Tensor:
        """自回归文本生成"""
        
        self.eval()
        
        for _ in range(max_new_tokens):
            # 如果序列太长，截断
            idx_cond = input_ids[:, -self.config.context_length:]
            
            # 前向传播，获取 logits
            logits, _ = self(idx_cond)
            
            # 只取最后一个位置的 logits
            logits = logits[:, -1, :]  # (batch, vocab_size)
            
            # 温度采样
            if temperature != 1.0:
                logits = logits / temperature
            
            # Top-k 采样：只保留概率最高的 k 个 token
            if top_k is not None:
                v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < v[:, [-1]]] = float('-inf')
            
            # Top-p (nucleus) 采样：保留累积概率达到 p 的最小 token 集合
            if top_p is not None:
                sorted_logits, sorted_indices = torch.sort(logits, descending=True)
                cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
                sorted_indices_to_remove = cumulative_probs - F.softmax(sorted_logits, dim=-1) > top_p
                sorted_logits[sorted_indices_to_remove] = float('-inf')
                logits.scatter_(1, sorted_indices, sorted_logits)
            
            # 采样
            probs = F.softmax(logits, dim=-1)
            next_token = torch.multinomial(probs, num_samples=1)  # (batch, 1)
            
            # 追加到序列
            input_ids = torch.cat([input_ids, next_token], dim=1)
        
        return input_ids
```

---

## 2. AdamW 优化器实现

CS336 要求**从零实现 AdamW**，不能用 `torch.optim.AdamW`！

```python
class AdamW:
    """
    从零实现 AdamW 优化器
    论文：Decoupled Weight Decay Regularization (Loshchilov & Hutter, 2019)
    """
    
    def __init__(
        self,
        params,
        lr: float = 1e-4,
        betas: tuple = (0.9, 0.999),
        eps: float = 1e-8,
        weight_decay: float = 0.01,
    ):
        self.params = list(params)
        self.lr = lr
        self.beta1, self.beta2 = betas
        self.eps = eps
        self.weight_decay = weight_decay
        
        # 初始化一阶矩（动量）和二阶矩（方差）
        self.m = [torch.zeros_like(p) for p in self.params]  # 一阶矩
        self.v = [torch.zeros_like(p) for p in self.params]  # 二阶矩
        self.t = 0  # 时间步
    
    def zero_grad(self):
        """清零所有梯度"""
        for p in self.params:
            if p.grad is not None:
                p.grad.zero_()
    
    def step(self):
        """执行一步参数更新"""
        self.t += 1
        
        for i, p in enumerate(self.params):
            if p.grad is None:
                continue
            
            g = p.grad.data
            
            # 更新一阶矩（指数移动平均）
            self.m[i] = self.beta1 * self.m[i] + (1 - self.beta1) * g
            
            # 更新二阶矩
            self.v[i] = self.beta2 * self.v[i] + (1 - self.beta2) * g ** 2
            
            # 偏差修正（早期步骤时 m 和 v 会偏向 0）
            m_hat = self.m[i] / (1 - self.beta1 ** self.t)
            v_hat = self.v[i] / (1 - self.beta2 ** self.t)
            
            # AdamW 的关键：weight decay 直接作用于参数，而不是梯度
            # 这比 L2 正则化（Adam+L2）在实践中效果更好
            p.data -= self.lr * self.weight_decay * p.data
            
            # Adam 更新
            p.data -= self.lr * m_hat / (torch.sqrt(v_hat) + self.eps)
```

---

## 3. 训练循环

```python
def train(config: GPTConfig, data_path: str):
    """完整训练循环"""
    
    # 设备配置
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"使用设备: {device}")
    
    # 创建模型
    model = GPTLanguageModel(config).to(device)
    
    # 创建优化器
    optimizer = AdamW(
        model.parameters(),
        lr=3e-4,
        betas=(0.9, 0.95),
        weight_decay=0.1,
    )
    
    # 学习率调度：cosine annealing with warmup
    def get_lr(step: int, warmup_steps: int = 100, total_steps: int = 10000) -> float:
        if step < warmup_steps:
            return step / warmup_steps  # 线性 warmup
        progress = (step - warmup_steps) / (total_steps - warmup_steps)
        return 0.5 * (1 + math.cos(math.pi * progress))  # cosine decay
    
    # 加载数据
    with open(data_path, 'r') as f:
        text = f.read()
    
    # 简单的数据加载（实际项目中需要更完善的 DataLoader）
    data = torch.tensor(tokenizer.encode(text), dtype=torch.long)
    
    def get_batch(batch_size: int = 32, seq_len: int = 256):
        """随机采样一个 batch"""
        ix = torch.randint(len(data) - seq_len, (batch_size,))
        x = torch.stack([data[i:i+seq_len] for i in ix]).to(device)
        y = torch.stack([data[i+1:i+seq_len+1] for i in ix]).to(device)
        return x, y
    
    # 训练循环
    model.train()
    for step in range(10000):
        # 更新学习率
        lr = get_lr(step)
        for param_group in optimizer.params:
            pass  # 简化版，实际需要更新 optimizer.lr
        
        # 获取 batch
        x, y = get_batch()
        
        # 前向传播
        logits, loss = model(x, y)
        
        # 反向传播
        optimizer.zero_grad()
        loss.backward()
        
        # 梯度裁剪（防止梯度爆炸）
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        
        # 更新参数
        optimizer.step()
        
        if step % 100 == 0:
            print(f"step {step:5d} | loss {loss.item():.4f}")
```

---

## 4. 面试核心问题

### Q1：交叉熵损失的计算过程是什么？

**答：** 语言模型训练使用负对数似然（NLL）损失，等价于交叉熵：
1. 模型输出 logits (vocab_size 维)
2. 通过 softmax 转为概率分布
3. 取目标词 t 对应的概率 p_t
4. 损失 = -log(p_t)（概率越高，损失越小）

整个序列的损失取平均：$L = -\frac{1}{T}\sum_{t=1}^T \log p(x_t | x_{<t})$

### Q2：为什么要做梯度裁剪（gradient clipping）？

**答：** 深层网络在反向传播时可能出现梯度爆炸（某些方向的梯度变得非常大），导致参数更新步长过大，损坏已经学到的表示。梯度裁剪将梯度的 L2 范数限制在阈值以内（如 1.0），相当于"拉住"大步长的更新，保持训练稳定。

### Q3：AdamW 和 Adam 的区别？

**答：** 传统 Adam + L2 正则化 = 梯度中加入 `λ·θ`，但由于 Adam 的自适应学习率，正则化效果被削弱。AdamW（Decoupled Weight Decay）将权重衰减从梯度更新中分离出来，直接对参数做衰减：`θ -= lr · λ · θ`，这种实现在实践中效果更好。

### Q4：为什么要做 weight tying（输入embedding和输出投影共享权重）？

**答：** 输入 embedding 和输出 LM head 都需要将 token ID 映射到/从 d_model 维向量。直接共享这两个权重可以：1) 减少参数量（节省 vocab_size × d_model 个参数）；2) 让这两个表示保持一致性（理论上有助于训练）；3) 实践中效果相当或略好。

---

## ✅ 本章检查清单

- [ ] 能从零写出完整的 GPT 模型类
- [ ] 能实现 AdamW（理解一阶矩、二阶矩、偏差修正）
- [ ] 能搭建完整训练循环（前向、反向、梯度裁剪、更新）
- [ ] 理解 cosine learning rate schedule 和 warmup 的作用
- [ ] 在 TinyStories 数据集上成功训练并生成文本

**→ 下一章：[GPU系统优化与FlashAttention](../09_GPU系统优化与FlashAttention/README.md)**
