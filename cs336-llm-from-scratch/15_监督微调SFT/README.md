# 第15章：监督微调（SFT）

> **本章目标：** 理解 SFT 如何将预训练基础模型变成能对话的助手，实现基础的微调流程。

---

## 1. 什么是 SFT？

**预训练基础模型**（Base Model）会补全任何文本，但不懂如何"回答问题"：

```
输入: "What is the capital of France?"
基础模型输出: "What is the capital of Germany? What is the capital of..."
（继续生成问题，而不是回答！）
```

**SFT（Supervised Fine-tuning，监督微调）** 用 (指令, 回答) 对训练，让模型学会按指令回答：

```
输入: "What is the capital of France?"
SFT后输出: "The capital of France is Paris."
```

---

## 2. SFT 数据格式

### 2.1 Chat Template（对话模板）

不同模型有不同的对话格式，必须严格匹配：

```python
# Llama 3 的 chat template
def format_llama3(messages: list) -> str:
    """
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "2+2 equals 4."},
    ]
    """
    formatted = "<|begin_of_text|>"
    for msg in messages:
        formatted += f"<|start_header_id|>{msg['role']}<|end_header_id|>\n\n"
        formatted += msg['content']
        formatted += "<|eot_id|>"
    
    # 添加 assistant 开始标记（用于生成）
    if messages[-1]['role'] != 'assistant':
        formatted += "<|start_header_id|>assistant<|end_header_id|>\n\n"
    
    return formatted
```

### 2.2 损失 Mask（只在 assistant 回答上计算损失）

```python
def create_sft_labels(input_ids: list, tokenizer) -> list:
    """
    SFT 训练中，只对 assistant 的回答部分计算损失
    其他部分（system prompt、user输入）设为 -1（忽略）
    """
    labels = [-1] * len(input_ids)
    
    # 找到 assistant 回答的区间
    assistant_start = tokenizer.encode("<|start_header_id|>assistant<|end_header_id|>\n\n")
    eot_token = tokenizer.encode("<|eot_id|>")
    
    # ... 标记 assistant 区间为真实标签
    # 逻辑：找到每个 assistant 标记后的内容，设置 labels = input_ids
    
    return labels
```

---

## 3. SFT 训练代码

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from torch.utils.data import Dataset, DataLoader
import torch

class SFTDataset(Dataset):
    def __init__(self, data: list, tokenizer, max_length: int = 2048):
        self.data = data
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        
        # 格式化对话
        text = format_llama3(item['messages'])
        
        # 分词
        encoding = self.tokenizer(
            text,
            max_length=self.max_length,
            truncation=True,
            return_tensors='pt',
        )
        
        input_ids = encoding['input_ids'].squeeze()
        
        # 创建 labels（只在 assistant 回答上计算损失）
        labels = input_ids.clone()
        # ... 将非assistant部分设为 -100（cross_entropy 忽略）
        
        return {
            'input_ids': input_ids,
            'labels': labels,
        }


def train_sft(model, train_dataset, eval_dataset, num_epochs=3, lr=2e-5):
    """SFT 训练循环"""
    
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    
    train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True)
    
    for epoch in range(num_epochs):
        model.train()
        total_loss = 0
        
        for batch in train_loader:
            input_ids = batch['input_ids'].to(model.device)
            labels = batch['labels'].to(model.device)
            
            outputs = model(input_ids=input_ids, labels=labels)
            loss = outputs.loss
            
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(train_loader)
        print(f"Epoch {epoch+1}: avg_loss={avg_loss:.4f}")
```

---

## 4. LoRA（低秩适配）

全量微调所有参数成本很高。LoRA 只训练少量额外参数：

```python
# LoRA 的核心思想：不直接修改权重 W，而是学习低秩更新 ΔW = BA
# W_new = W_frozen + BA
# 其中 B: (d_model, r), A: (r, d_model), r << d_model

import torch.nn as nn

class LoRALinear(nn.Module):
    def __init__(self, original_linear: nn.Linear, rank: int = 16, alpha: float = 16.0):
        super().__init__()
        self.original = original_linear
        
        d_out, d_in = original_linear.weight.shape
        self.lora_A = nn.Parameter(torch.randn(rank, d_in) * 0.01)
        self.lora_B = nn.Parameter(torch.zeros(d_out, rank))
        
        self.scaling = alpha / rank
        
        # 冻结原始权重
        for param in self.original.parameters():
            param.requires_grad = False
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # 原始输出 + LoRA 更新
        return self.original(x) + (x @ self.lora_A.T @ self.lora_B.T) * self.scaling
```

LoRA 的优点：
- 可训练参数量减少 100x
- 不同任务可以有不同 LoRA 权重（共享基础模型）
- 推理时可以合并 W = W + BA（无额外开销）

---

## 5. 面试题

**Q：SFT 和预训练的损失函数有什么区别？**

A：预训练计算所有 token 的损失（next token prediction）。SFT 只计算 **assistant 回答部分** 的损失，system prompt 和 user 输入的部分 label 设为 -100（cross_entropy 忽略这些位置）。原因：我们希望模型学习的是"给定问题，如何回答"，而不是"如何提问"。

**Q：LoRA 为什么有效？为什么低秩更新足够？**

A：实验发现，微调中权重的变化矩阵 ΔW 具有低内在秩（intrinsic rank）——大部分信息可以用少数几个方向来表示。这说明从一个任务迁移到另一个任务所需的"知识增量"是低维的。因此，用低秩矩阵 BA 来参数化 ΔW 在实践中效果与全量微调相当，但参数量减少了数十甚至数百倍。

**→ 下一章：[强化学习RLHF与DPO](../16_强化学习RLHF与DPO/README.md)**
