# 第07章：分词器BPE从零实现

> **本章目标：** 理解 BPE 分词器的工作原理，从零实现一个可用的 BPE 分词器，这是 CS336 作业1的第一个任务。

---

## 🎯 学完本章你能做什么？

- [ ] 解释为什么需要分词器，以及不同分词方法的优缺点
- [ ] 理解 BPE 算法的完整流程
- [ ] 从零实现 BPE 分词器（训练 + 编码 + 解码）
- [ ] 回答面试中关于分词器的所有问题

---

## 1. 为什么需要分词器？

神经网络只能处理数字，不能直接处理文字。分词器（Tokenizer）的工作是：

```
"Hello, World!" → [15496, 11, 2159, 0]
```

将文字转换为数字序列（token IDs），供模型处理。

### 1.1 三种分词策略

| 策略 | 例子 | 优点 | 缺点 |
|------|------|------|------|
| **字符级别** | "Hello" → ['H','e','l','l','o'] | 词表小（256个字符） | 序列太长，难以学习长距离依赖 |
| **词级别** | "Hello" → ['Hello'] | 语义单位清晰 | 词表巨大，无法处理未知词 |
| **子词级别（BPE）** | "Hello" → ['Hel','lo'] | 平衡词表大小和序列长度 | 较复杂 |

**现代 LLM（GPT、Llama 等）都使用 BPE（字节对编码）！**

---

## 2. BPE 算法详解

### 2.1 核心思想

> 从字符级别开始，反复合并**最频繁出现的相邻字节对**，直到词表达到目标大小。

### 2.2 训练过程（逐步演示）

假设训练语料：
```
"low low low low low lowest newest newest newest mowed mowed"
```

**初始状态：** 按字符分割（加 `</w>` 标记词尾）
```
词汇: {'l o w </w>': 5, 'l o w e s t </w>': 1, 'n e w e s t </w>': 3, 'm o w e d </w>': 2}
```

**第1次合并：** 找出现最频繁的相邻对
```
统计所有相邻对的频率:
('e', 's'): 4  ← 最频繁！(newest × 3 + lowest × 1)
('s', 't'): 4  ← 同频率
...
合并 ('e', 's') → 'es'
```

**第2次合并：**
```
合并 ('es', 't') → 'est'  ← 'lowest' 和 'newest' 中都有
```

**以此类推，直到词表大小达到目标...**

### 2.3 编码过程

训练完成后，有了一个合并规则列表（merges）和词表（vocab）。编码新文本时：
1. 将文本分成字节
2. 按照 merges 的顺序，依次应用合并规则
3. 最终得到 token IDs

---

## 3. 从零实现 BPE 分词器

这是 CS336 作业1的核心代码，完整实现：

```python
from collections import defaultdict
from typing import Dict, List, Tuple, Optional
import regex as re  # 注意：使用 regex 库，不是 re，支持 Unicode

class BPETokenizer:
    """
    CS336 作业1风格的 BPE 分词器实现
    参考 OpenAI tiktoken 和 Andrej Karpathy 的 minbpe
    """
    
    # GPT-2 使用的正则表达式，用于预分词
    # 这个正则将文本分成：单词、空格+单词、数字、标点等片段
    GPT2_SPLIT_PATTERN = r"""'(?:[sdmt]|ll|ve|re)|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+"""
    
    def __init__(self):
        self.merges: Dict[Tuple[int, int], int] = {}  # (byte1, byte2) → merged_id
        self.vocab: Dict[int, bytes] = {}              # id → bytes
        self._build_base_vocab()
    
    def _build_base_vocab(self):
        """初始化：256个字节作为基础词表"""
        for i in range(256):
            self.vocab[i] = bytes([i])
    
    def _get_stats(self, ids: List[List[int]]) -> Dict[Tuple[int, int], int]:
        """统计所有相邻 token 对的出现频率"""
        counts = defaultdict(int)
        for chunk_ids in ids:
            for pair in zip(chunk_ids, chunk_ids[1:]):
                counts[pair] += 1
        return counts
    
    def _merge(self, ids: List[int], pair: Tuple[int, int], new_id: int) -> List[int]:
        """将列表中所有出现的 pair 替换为 new_id"""
        result = []
        i = 0
        while i < len(ids):
            if i < len(ids) - 1 and ids[i] == pair[0] and ids[i+1] == pair[1]:
                result.append(new_id)
                i += 2
            else:
                result.append(ids[i])
                i += 1
        return result
    
    def train(self, text: str, vocab_size: int, verbose: bool = False):
        """
        在文本上训练 BPE 分词器
        
        Args:
            text: 训练文本
            vocab_size: 目标词表大小（必须 > 256）
            verbose: 是否打印合并过程
        """
        assert vocab_size >= 256, "词表大小必须至少 256（字节数量）"
        num_merges = vocab_size - 256
        
        # 1. 预分词：用正则把文本分成若干"chunk"（不跨越单词边界合并）
        compile_pattern = re.compile(self.GPT2_SPLIT_PATTERN)
        text_chunks = re.findall(compile_pattern, text)
        
        # 2. 将每个 chunk 转换为字节 ID 列表
        ids = [list(chunk.encode('utf-8')) for chunk in text_chunks]
        
        # 3. 反复执行合并
        for i in range(num_merges):
            # 统计相邻对频率
            stats = self._get_stats(ids)
            if not stats:
                break
            
            # 找最频繁的对
            best_pair = max(stats, key=stats.get)
            new_id = 256 + i  # 新 token 的 ID
            
            # 执行合并
            ids = [self._merge(chunk_ids, best_pair, new_id) for chunk_ids in ids]
            
            # 记录这次合并
            self.merges[best_pair] = new_id
            self.vocab[new_id] = self.vocab[best_pair[0]] + self.vocab[best_pair[1]]
            
            if verbose:
                print(f"合并 {i+1}/{num_merges}: {best_pair} → {new_id} "
                      f"({self.vocab[new_id]}) 频率={stats[best_pair]}")
        
        print(f"训练完成！词表大小: {len(self.vocab)}")
    
    def encode(self, text: str) -> List[int]:
        """将文本编码为 token ID 列表"""
        compile_pattern = re.compile(self.GPT2_SPLIT_PATTERN)
        text_chunks = re.findall(compile_pattern, text)
        
        ids = []
        for chunk in text_chunks:
            chunk_ids = list(chunk.encode('utf-8'))
            # 按照训练时的顺序应用合并规则
            for pair, new_id in self.merges.items():
                chunk_ids = self._merge(chunk_ids, pair, new_id)
            ids.extend(chunk_ids)
        
        return ids
    
    def decode(self, ids: List[int]) -> str:
        """将 token ID 列表解码回文本"""
        tokens = b''.join(self.vocab[i] for i in ids)
        return tokens.decode('utf-8', errors='replace')
    
    def save(self, file_prefix: str):
        """保存分词器到文件"""
        # 保存模型文件
        model_file = file_prefix + '.model'
        with open(model_file, 'w') as f:
            f.write("bpe v1\n")
            for (p0, p1), idx in self.merges.items():
                f.write(f"{p0} {p1}\n")
        print(f"已保存到 {model_file}")
    
    def load(self, model_file: str):
        """从文件加载分词器"""
        self.merges = {}
        self.vocab = {}
        self._build_base_vocab()
        
        idx = 256
        with open(model_file, 'r') as f:
            version = f.readline().strip()
            assert version == "bpe v1"
            for line in f:
                p0, p1 = map(int, line.split())
                self.merges[(p0, p1)] = idx
                self.vocab[idx] = self.vocab[p0] + self.vocab[p1]
                idx += 1
```

### 3.1 使用示例

```python
# 训练
tokenizer = BPETokenizer()
with open('data/tiny_shakespeare.txt', 'r') as f:
    text = f.read()

tokenizer.train(text, vocab_size=1000, verbose=True)

# 编码
text = "To be or not to be, that is the question."
ids = tokenizer.encode(text)
print(ids)  # [1868, 307, 393, 407, 284, 307, 11, 326, 318, 262, 1808, 13]

# 解码
decoded = tokenizer.decode(ids)
print(decoded)  # "To be or not to be, that is the question."
assert decoded == text  # 应该完全一致
```

---

## 4. 特殊 Token

实际的 LLM 分词器还需要处理特殊 token：

```python
# 常见特殊 token
SPECIAL_TOKENS = {
    '<|endoftext|>': 50256,  # GPT-2 的文本结束标记
    '<|pad|>': 50257,        # 填充 token
    '<|unk|>': 50258,        # 未知 token
}

# CS336 作业1中，你需要支持自定义特殊 token
tokenizer = BPETokenizer()
tokenizer.train(text, vocab_size=1000)
tokenizer.add_special_tokens(['<|endoftext|>'])

# 特殊 token 不会被分词，整体作为一个 token
ids = tokenizer.encode("Hello<|endoftext|>World")
# <|endoftext|> 整体变成一个 ID
```

---

## 5. 面试高频题

### Q1：BPE 分词器是怎么工作的？

**答：** BPE（Byte Pair Encoding，字节对编码）是一种子词分词算法：
1. **训练阶段**：从所有字节（256个）作为初始词表开始，统计训练语料中所有相邻字节对的频率，将最频繁的对合并为新token，重复这个过程直到词表达到目标大小。
2. **编码阶段**：将文本转为字节序列，然后按照训练时记录的合并顺序依次执行合并操作。
3. **解码阶段**：直接将每个 token ID 对应的字节序列拼接起来，解码为 UTF-8 文本。

### Q2：为什么用 BPE 而不是简单的词级别分词？

**答：** 词级别分词有两大问题：
1. **词表爆炸**：英语有数百万个单词，加上各种形态变化（run/runs/running/ran），词表会非常大。
2. **OOV问题**：遇到词表中没有的词（Out of Vocabulary）无法处理，比如专有名词、新词。

BPE 通过子词粒度解决了这两个问题：常见词保留完整形式，罕见词被拆成常见的子词片段，不存在 OOV 问题。

### Q3：分词器的词表大小如何选择？

**答：** 这是一个权衡：
- **词表太小**（如1000）：序列很长，模型需要处理更多 token，计算开销大
- **词表太大**（如100万）：每个 token 对应更多语义信息，但词表太大占用大量内存，且稀有 token 训练不充分

实践中：
- GPT-2：50,257
- GPT-4（tiktoken cl100k_base）：100,277
- Llama 3：128,256
- **CS336 作业1**：约 32,000（可以自行调整实验）

### Q4：为什么分词器训练时要先用正则预分词？

**答：** 防止跨越单词边界的不自然合并。例如，"the end" 中的 "e" 和 " e"（空格+e）不应该被合并，因为这没有语义意义。通过正则表达式（如 GPT-2 的模式），先将文本分成"有意义的chunk"（单词、数字、标点等），确保合并只在同一 chunk 内发生。

---

## ✅ 本章检查清单

- [ ] 理解字符级/词级/子词级分词的优缺点
- [ ] 能手写 BPE 训练算法（统计 + 合并 + 记录）
- [ ] 能实现 encode 和 decode 方法
- [ ] 回答所有面试题

**→ 下一章：[从零实现完整Transformer语言模型](../08_从零实现完整Transformer语言模型/README.md)**
