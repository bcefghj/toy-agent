# 第17章：推理优化与部署

> **本章目标：** 理解大模型推理的性能瓶颈，掌握 KV Cache、量化、批处理等关键优化技术。

---

## 1. 推理的挑战

训练 vs 推理的不同：

| | 训练 | 推理 |
|--|------|------|
| Batch size | 大（32-512） | 小（通常1） |
| 主要瓶颈 | Compute-bound | Memory-bound |
| 显存需求 | 参数 + 梯度 + 激活 | 参数 + KV Cache |

---

## 2. KV Cache（键值缓存）

**问题**：自回归生成中，每生成一个新 token 都要重新计算所有历史 token 的 K 和 V。

```
生成第100个token时：
需要计算 token 1-99 的 K、V，以及 token 100 的 Q
但 token 1-99 的 K、V 在生成第99个 token 时已经算过了！
```

**KV Cache**：缓存历史 token 的 K 和 V，避免重复计算。

```python
class GPTWithKVCache(nn.Module):
    def __init__(self, config):
        super().__init__()
        # ... 模型初始化
        
        # KV Cache 存储
        self.kv_cache = None
    
    def init_kv_cache(self, batch_size: int, max_seq_len: int, device):
        """初始化 KV Cache（推理开始前调用）"""
        num_layers = self.config.num_layers
        num_heads = self.config.num_heads
        head_dim = self.config.d_model // num_heads
        
        # 为每层存储 K 和 V
        self.kv_cache = {
            'k': torch.zeros(num_layers, batch_size, num_heads, max_seq_len, head_dim, device=device),
            'v': torch.zeros(num_layers, batch_size, num_heads, max_seq_len, head_dim, device=device),
            'length': 0,  # 当前已缓存的长度
        }
    
    @torch.no_grad()
    def generate_with_cache(self, input_ids, max_new_tokens=100):
        """使用 KV Cache 的生成函数"""
        
        batch_size = input_ids.shape[0]
        max_seq_len = input_ids.shape[1] + max_new_tokens
        self.init_kv_cache(batch_size, max_seq_len, input_ids.device)
        
        # Prefill 阶段：处理整个 prompt（并行）
        logits = self.forward_with_cache(input_ids)
        
        generated = input_ids.clone()
        
        # Decode 阶段：逐 token 生成
        for _ in range(max_new_tokens):
            next_token = logits[:, -1, :].argmax(dim=-1, keepdim=True)
            generated = torch.cat([generated, next_token], dim=1)
            
            # 只处理新的 token（利用缓存的历史 K、V）
            logits = self.forward_with_cache(next_token)
        
        return generated
```

### KV Cache 的显存开销：

```python
# 每个 token 的 KV Cache 大小
# = num_layers × 2（K和V）× num_heads × head_dim × bytes_per_element
# 对于 Llama-7B（32层，32头，head_dim=128，fp16）：
kv_per_token = 32 * 2 * 32 * 128 * 2  # = 524,288 bytes ≈ 0.5MB
# 生成 2048 token 的 KV Cache ≈ 1GB！
```

---

## 3. 量化（Quantization）

将 float32（4字节）或 float16（2字节）参数压缩为 int8（1字节）或 int4（0.5字节）。

### INT8 量化：

```python
def quantize_int8(tensor: torch.Tensor) -> tuple:
    """将 fp32 张量量化为 int8"""
    scale = tensor.abs().max() / 127.0
    quantized = (tensor / scale).round().clamp(-128, 127).to(torch.int8)
    return quantized, scale

def dequantize_int8(quantized: torch.Tensor, scale: float) -> torch.Tensor:
    """反量化：int8 → fp32"""
    return quantized.float() * scale

# 精度损失评估
original = torch.randn(1000)
quantized, scale = quantize_int8(original)
restored = dequantize_int8(quantized, scale)
error = (original - restored).abs().mean()
print(f"量化误差（MAE）: {error:.6f}")
```

### 主流量化方法：

| 方法 | 压缩比 | 精度损失 | 说明 |
|------|--------|---------|------|
| FP16 | 2x | 极小 | 几乎无损 |
| INT8 | 4x | 小 | 需要校准 |
| INT4 (GPTQ) | 8x | 中等 | 需要量化感知训练/校准 |
| 2-bit | 16x | 大 | 精度明显下降 |

---

## 4. 推测解码（Speculative Decoding）

**思想**：用小模型（draft model）快速生成多个候选 token，用大模型（target model）一次验证多个 token。

```
传统解码：
大模型生成 token1 → 大模型生成 token2 → ... → 慢！

推测解码：
小模型快速生成 [token1, token2, token3, token4, token5]
大模型一次验证 5 个（并行！）→ 平均每步生成多个 token → 快 2-3x
```

---

## 5. 批处理优化

### Continuous Batching（连续批处理）

传统静态批处理的问题：不同请求完成时间不同，早完成的 GPU 资源浪费。

Continuous Batching：完成一个请求后立即加入新请求，保持 GPU 持续工作。

---

## 6. 面试题

**Q：KV Cache 的作用和代价是什么？**

A：KV Cache 缓存每层 Transformer 的历史 token 的 K 和 V 矩阵，避免自回归生成时重复计算。作用：生成速度从 O(n²) 降至 O(n)（n是序列长度）。代价：显存占用随序列长度线性增长，对长上下文推理（如128K token）显存压力很大。GQA（分组查询注意力）通过让多个 Query 头共享 K、V 来减小 KV Cache 大小。

**Q：模型量化会降低精度，为什么还要做？**

A：推理场景下，速度和成本比训练时更重要。INT8 量化通常只带来<1%的性能损失，但模型大小减半，推理速度提升约2倍，可以在同等硬件上服务更多并发请求，大幅降低每次推理成本。对于边缘部署（手机、嵌入式），量化是必须的。

**→ 下一章：[完整项目实战](../18_完整项目实战/README.md)**
