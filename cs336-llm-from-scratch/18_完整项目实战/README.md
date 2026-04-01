# 第18章：完整项目实战

> **本章目标：** 把前17章的知识整合起来，完成一个端到端的大模型训练项目，这是你简历上的核心内容。

---

## 🎯 项目目标

从零训练一个能在 GSM8K 数学推理任务上取得良好成绩的小语言模型：

```
输入：小学数学应用题
输出：分步推理过程 + 最终答案

例：
Q: Tom has 5 apples. He buys 3 more. Then gives 2 to his sister. How many does he have?
A: Tom starts with 5 apples.
   He buys 3 more: 5 + 3 = 8 apples.
   He gives 2 to his sister: 8 - 2 = 6 apples.
   Tom has #### 6 apples.
```

---

## 项目结构

```
my_llm_project/
├── tokenizer/
│   ├── train_bpe.py        # 训练 BPE 分词器
│   └── tokenizer.py        # 分词器类
├── model/
│   ├── config.py           # 模型配置
│   ├── attention.py        # Multi-Head Attention
│   ├── transformer.py      # Transformer Block
│   └── gpt.py              # 完整 GPT 模型
├── training/
│   ├── optimizer.py        # AdamW 实现
│   ├── scheduler.py        # LR Schedule
│   └── trainer.py          # 训练循环
├── data/
│   ├── preprocess.py       # 数据预处理
│   └── dataset.py          # Dataset 类
├── alignment/
│   ├── sft.py              # SFT 微调
│   └── grpo.py             # GRPO 强化学习
├── evaluate/
│   └── gsm8k_eval.py       # GSM8K 评估
├── configs/
│   ├── small.yaml          # 小模型配置（测试用）
│   └── medium.yaml         # 中等模型配置
└── scripts/
    ├── train.sh            # 训练脚本
    └── evaluate.sh         # 评估脚本
```

---

## 阶段1：环境搭建与数据准备

```bash
# 1. 创建环境
conda create -n my_llm python=3.10
conda activate my_llm

# 2. 安装依赖
pip install torch transformers datasets
pip install triton einops regex
pip install wandb  # 训练监控
pip install accelerate  # 多GPU支持

# 3. 下载数据
python -c "
from datasets import load_dataset
ds = load_dataset('gsm8k', 'main')
ds.save_to_disk('./data/gsm8k')
print(f'训练集：{len(ds[\"train\"])}条，测试集：{len(ds[\"test\"])}条')
"

# 4. 下载预训练语料（用于 BPE 训练）
# TinyStories：约476MB，适合入门
python -c "
from datasets import load_dataset
ds = load_dataset('roneneldan/TinyStories', split='train[:5%]')  # 取5%
with open('./data/tinystories_train.txt', 'w') as f:
    for item in ds:
        f.write(item['text'] + '\n')
"
```

---

## 阶段2：训练 BPE 分词器

```python
# scripts/01_train_tokenizer.py

from tokenizer.tokenizer import BPETokenizer

# 训练分词器
tokenizer = BPETokenizer()

with open('./data/tinystories_train.txt') as f:
    text = f.read()

tokenizer.train(text, vocab_size=8192, verbose=True)
tokenizer.save('./checkpoints/tokenizer')

# 测试
test_text = "The quick brown fox jumps over the lazy dog."
ids = tokenizer.encode(test_text)
print(f"原文：{test_text}")
print(f"Token IDs：{ids}")
print(f"Token 数量：{len(ids)}")
decoded = tokenizer.decode(ids)
print(f"解码：{decoded}")
assert decoded == test_text, "分词器编解码不一致！"
print("✅ 分词器测试通过！")
```

---

## 阶段3：从零训练基础模型

```python
# scripts/02_pretrain.py

import torch
import wandb
from model.gpt import GPTLanguageModel, GPTConfig
from training.trainer import Trainer

# 小模型配置（在笔记本CPU上也能跑）
config = GPTConfig(
    vocab_size=8192,
    context_length=256,
    d_model=256,
    num_layers=6,
    num_heads=8,
    d_ff=1024,
)

# 中等模型（需要GPU）
# config = GPTConfig(
#     vocab_size=8192,
#     context_length=512,
#     d_model=512,
#     num_layers=12,
#     num_heads=8,
#     d_ff=2048,
# )

model = GPTLanguageModel(config)
print(f"参数量：{sum(p.numel() for p in model.parameters())/1e6:.1f}M")

# 初始化 wandb 监控（可选）
wandb.init(project="cs336-llm", name="pretrain-small")

trainer = Trainer(
    model=model,
    train_data_path='./data/tinystories_train.txt',
    val_data_path='./data/tinystories_val.txt',
    tokenizer_path='./checkpoints/tokenizer',
    # 训练超参数
    batch_size=32,
    learning_rate=3e-4,
    max_steps=10000,
    warmup_steps=500,
    grad_clip=1.0,
    weight_decay=0.1,
    # 保存设置
    save_dir='./checkpoints/pretrain',
    eval_interval=500,
    log_interval=100,
)

trainer.train()
```

---

## 阶段4：SFT 微调（让模型会做数学）

```python
# scripts/03_sft.py

from alignment.sft import SFTTrainer
from datasets import load_dataset

# 加载 GSM8K 数据集
gsm8k = load_dataset("gsm8k", "main")

# 格式化为对话格式
def format_gsm8k(example):
    return {
        "messages": [
            {"role": "user", "content": example["question"]},
            {"role": "assistant", "content": example["answer"]},
        ]
    }

train_data = [format_gsm8k(ex) for ex in gsm8k["train"]]

sft_trainer = SFTTrainer(
    base_model_path='./checkpoints/pretrain/best.pt',
    train_data=train_data,
    learning_rate=2e-5,
    num_epochs=3,
    batch_size=8,
    save_dir='./checkpoints/sft',
)

sft_trainer.train()
```

---

## 阶段5：GRPO 强化学习（提升推理能力）

```python
# scripts/04_grpo.py

from alignment.grpo import GRPOTrainer
import re

def verify_gsm8k_answer(question: str, response: str, gold_answer: str) -> float:
    """验证数学题答案，返回 0 或 1"""
    # 提取模型回答中 #### 后面的数字
    match = re.search(r'####\s*([\d,]+)', response)
    if not match:
        return 0.0
    
    predicted = match.group(1).replace(',', '')
    gold = gold_answer.split('####')[-1].strip().replace(',', '')
    
    return 1.0 if predicted == gold else 0.0

grpo_trainer = GRPOTrainer(
    policy_model_path='./checkpoints/sft/best.pt',
    ref_model_path='./checkpoints/sft/best.pt',  # 参考模型不更新
    train_data=gsm8k["train"],
    verify_fn=verify_gsm8k_answer,
    num_samples_per_question=8,  # G=8
    learning_rate=1e-6,
    beta=0.01,
    save_dir='./checkpoints/grpo',
)

grpo_trainer.train()
```

---

## 阶段6：评估与结果记录

```python
# scripts/05_evaluate.py

from evaluate.gsm8k_eval import evaluate_gsm8k
import json

results = {}

# 评估各阶段模型
for checkpoint_name, model_path in [
    ("pretrain", "./checkpoints/pretrain/best.pt"),
    ("sft", "./checkpoints/sft/best.pt"),
    ("grpo", "./checkpoints/grpo/best.pt"),
]:
    acc = evaluate_gsm8k(model_path, num_samples=500)
    results[checkpoint_name] = acc
    print(f"{checkpoint_name}: {acc*100:.1f}%")

# 保存结果（用于简历/README）
with open('./results/gsm8k_results.json', 'w') as f:
    json.dump(results, f, indent=2)

# 打印结果对比
print("\n=== 最终结果 ===")
print(f"预训练基础模型: {results['pretrain']*100:.1f}%")
print(f"SFT 微调后:     {results['sft']*100:.1f}%")
print(f"GRPO 对齐后:    {results['grpo']*100:.1f}%")
print(f"提升幅度: {(results['grpo']-results['pretrain'])*100:.1f}个百分点")
```

---

## 关键实验记录模板

完成项目后，记录以下指标用于简历和面试：

```markdown
## 实验结果

### 模型规模
- 参数量：XXM
- 训练数据：XX tokens (TinyStories + GSM8K)
- 训练时间：XX 小时（GPU: XX）

### 预训练
- 最终 loss：X.XX
- 最终 perplexity：XX.X
- 训练步数：XX,000

### SFT 微调
- GSM8K 准确率：XX%（无SFT基线：XX%）

### GRPO 对齐
- GSM8K 准确率：XX%（SFT基线：XX%，提升：+XX%）

### 系统优化（如果做了）
- Flash Attention vs Naive：显存节省 XX%，速度提升 Xx
- DDP 2卡加速比：X.Xx（通信开销 XX%）
```

---

## 踩坑记录（面试时可以讲！）

1. **BPE 分词器**：最初没有处理 Unicode 导致中文编码错误，后来改用 regex 库的 Unicode-aware 正则
2. **RoPE 实现**：维度对应关系搞错了（偶数维度和奇数维度的旋转方向），通过与 transformers 库对比才发现
3. **Loss 不下降**：检查发现 labels 的 mask 没做对，导致连 padding 的 loss 也在计算
4. **GRPO**：早期实现中忘记 normalize advantage，导致训练不稳定；加了 group normalization 后稳定了

---

## ✅ 完成标志

- [ ] BPE 分词器可以编解码任意文本（含 Unicode）
- [ ] 模型在 TinyStories 上 loss 降到 2.0 以下
- [ ] SFT 后模型能给出格式正确的数学解题步骤
- [ ] GRPO 后 GSM8K 准确率相比 SFT 有可测量的提升
- [ ] 所有实验结果有数据记录，可以在面试中引用

**→ 最后一章：[面试准备与简历写法](../19_面试准备与简历写法/README.md)**
