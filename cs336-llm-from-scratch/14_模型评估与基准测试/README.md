# 第14章：模型评估与基准测试

> **本章目标：** 理解语言模型的评估方法，包括困惑度、标准benchmark，以及如何解读评估结果。

---

## 1. 为什么模型评估很难？

语言模型的评估比分类模型难得多：
- 语言生成是开放性的，没有唯一正确答案
- 不同任务需要不同能力（推理、知识、代码...）
- 高分benchmark不一定代表实际使用效果好

---

## 2. 困惑度（Perplexity）

最基础的自动化指标：

$$\text{PPL} = e^{-\frac{1}{N}\sum_{i=1}^{N}\log P(x_i|x_{<i})}$$

```python
def compute_perplexity(model, tokenizer, text: str, device='cuda') -> float:
    """计算模型在给定文本上的困惑度"""
    
    model.eval()
    encodings = tokenizer.encode(text)
    input_ids = torch.tensor([encodings]).to(device)
    
    with torch.no_grad():
        outputs = model(input_ids, labels=input_ids)
        loss = outputs.loss  # 交叉熵损失
    
    return torch.exp(loss).item()

# 解读困惑度：
# PPL=10: 模型平均在10个词中选对下一个词（好）
# PPL=100: 模型平均在100个词中选对（差）
# GPT-4 在 WikiText-103 上约 PPL=5-8
```

---

## 3. 标准 Benchmark

### 3.1 知识与推理类

| Benchmark | 类型 | 说明 |
|-----------|------|------|
| **MMLU** | 多选题 | 57个学科知识测试 |
| **HellaSwag** | 常识推理 | 选择最合理的句子续写 |
| **ARC** | 科学问答 | 小学/中学科学题 |
| **TruthfulQA** | 事实性 | 测试模型是否会生成错误信息 |

### 3.2 数学与代码类

| Benchmark | 说明 |
|-----------|------|
| **GSM8K** | 小学数学应用题，链式推理 |
| **MATH** | 竞赛数学，5个难度级别 |
| **HumanEval** | 代码生成，LeetCode 风格 |
| **MBPP** | 基础 Python 编程题 |

### 3.3 代码示例：评估 GSM8K

```python
from datasets import load_dataset
import re

def evaluate_gsm8k(model, tokenizer, num_samples=100):
    """在 GSM8K 上评估模型的数学推理能力"""
    
    dataset = load_dataset("gsm8k", "main", split="test")
    correct = 0
    
    for item in dataset.select(range(num_samples)):
        question = item['question']
        gold_answer = item['answer'].split('####')[-1].strip()
        
        # 构建 prompt
        prompt = f"Question: {question}\nLet's solve step by step:\n"
        
        # 模型生成
        inputs = tokenizer.encode(prompt, return_tensors='pt').to(model.device)
        with torch.no_grad():
            outputs = model.generate(
                inputs,
                max_new_tokens=512,
                temperature=0.0,  # 贪心解码
            )
        
        generated = tokenizer.decode(outputs[0][inputs.shape[1]:])
        
        # 提取最终答案
        predicted = extract_final_answer(generated)
        
        if predicted == gold_answer:
            correct += 1
    
    accuracy = correct / num_samples
    print(f"GSM8K 准确率: {accuracy*100:.1f}%")
    return accuracy

def extract_final_answer(text: str) -> str:
    """从生成文本中提取最终数字答案"""
    # 查找 #### 后面的数字
    match = re.search(r'####\s*([\d,]+)', text)
    if match:
        return match.group(1).replace(',', '')
    # 或者找最后一个数字
    numbers = re.findall(r'\b\d+\b', text)
    return numbers[-1] if numbers else ""
```

---

## 4. 评估的注意事项

### 4.1 数据污染（Benchmark Contamination）

如果训练数据包含了 benchmark 的题目或答案，评估结果会虚高。

检测方法：
```python
# 检查训练数据中是否包含 benchmark 样本
def check_contamination(train_texts: list, benchmark_questions: list, threshold=0.8):
    """用 MinHash 检查训练数据是否包含 benchmark 题目"""
    contaminated = []
    for q in benchmark_questions:
        q_ngrams = get_ngrams(q)
        for text in train_texts:
            t_ngrams = get_ngrams(text)
            if jaccard_similarity(q_ngrams, t_ngrams) > threshold:
                contaminated.append(q)
                break
    return contaminated
```

### 4.2 Few-shot 评估

大多数 benchmark 用 few-shot 方式评估（提供几个示例）：

```python
few_shot_prompt = """
Question: If John has 5 apples and gives 3 to Mary, how many does he have?
Answer: John starts with 5 apples and gives away 3, so he has 5 - 3 = 2 apples. #### 2

Question: Sarah has 12 cookies. She eats 4. How many are left?
Answer: Sarah starts with 12 cookies and eats 4, so she has 12 - 4 = 8 cookies. #### 8

Question: {question}
Answer:
"""
```

---

## 5. 面试题

**Q：困惑度（Perplexity）越低一定越好吗？**

A：不一定。困惑度反映模型对测试集文本的"熟悉程度"，但有几个问题：1) 不同分词器的困惑度不可直接比较；2) 低困惑度不代表模型有推理能力或不产生幻觉；3) 测试集污染会导致困惑度虚低。实际评估需要结合多个维度的 benchmark（知识、推理、代码等）综合判断。

**→ 下一章：[监督微调SFT](../15_监督微调SFT/README.md)**
