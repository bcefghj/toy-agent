# 第13章：数据质量与去重

> **本章目标：** 理解并实现文本去重，尤其是 MinHash LSH 近似去重算法，这是大规模数据处理的核心技术。

---

## 1. 为什么要去重？

训练数据中的重复内容会：
1. **降低数据多样性**，模型"过度记忆"重复内容
2. **浪费计算资源**，反复学习相同内容
3. **数据污染**：测试集数据可能出现在训练集中（benchmark leakage）

研究表明，去重可以显著提升模型质量，相当于增加了等量的新数据。

---

## 2. 去重的层次

| 去重粒度 | 方法 | 适用场景 |
|---------|------|---------|
| **精确去重** | MD5/SHA哈希 | 完全相同的文档 |
| **近似去重** | MinHash LSH | 相似的文档（改写、爬取多次等） |
| **语义去重** | 句向量聚类 | 语义相似的文档（计算开销大） |

CS336 作业4主要做 **MinHash 近似去重**。

---

## 3. MinHash 算法

### 3.1 Jaccard 相似度

衡量两个集合相似度的标准指标：

$$J(A, B) = \frac{|A \cap B|}{|A \cup B|}$$

```python
def jaccard_similarity(A: set, B: set) -> float:
    intersection = len(A & B)
    union = len(A | B)
    return intersection / union if union > 0 else 0.0

# 例子
A = {'I', 'like', 'cats', 'and', 'dogs'}
B = {'I', 'like', 'cats', 'and', 'birds'}
print(jaccard_similarity(A, B))  # 4/6 ≈ 0.667
```

**问题**：直接比较每对文档，复杂度 O(n²)，n=10亿个文档时不可行。

### 3.2 MinHash 签名

**核心思想**：用一个短签名（如128个整数）近似代表集合，且两个集合签名相同的比例 ≈ Jaccard 相似度。

```python
import hashlib
import numpy as np

def get_ngrams(text: str, n: int = 5) -> set:
    """将文本转为 n-gram 字符集合"""
    # 先归一化：小写、移除多余空格
    text = ' '.join(text.lower().split())
    return {text[i:i+n] for i in range(len(text) - n + 1)}

def minhash_signature(ngrams: set, num_hashes: int = 128) -> np.ndarray:
    """
    计算 MinHash 签名
    对于每个哈希函数，取所有 n-gram 哈希值的最小值
    """
    signature = np.full(num_hashes, np.inf)
    
    for ngram in ngrams:
        # 用不同的种子生成 num_hashes 个哈希函数
        for i in range(num_hashes):
            # 简单实现：用种子 i 哈希
            hash_val = int(hashlib.md5(f"{i}:{ngram}".encode()).hexdigest(), 16)
            signature[i] = min(signature[i], hash_val)
    
    return signature.astype(np.int64)

def estimate_jaccard(sig1: np.ndarray, sig2: np.ndarray) -> float:
    """通过 MinHash 签名估计 Jaccard 相似度"""
    return np.mean(sig1 == sig2)

# 验证
text1 = "The quick brown fox jumps over the lazy dog"
text2 = "The quick brown fox jumps over the lazy cat"  # 只改了最后一个词

ngrams1 = get_ngrams(text1)
ngrams2 = get_ngrams(text2)

sig1 = minhash_signature(ngrams1)
sig2 = minhash_signature(ngrams2)

print(f"真实 Jaccard: {jaccard_similarity(ngrams1, ngrams2):.3f}")
print(f"MinHash 估计: {estimate_jaccard(sig1, sig2):.3f}")
```

### 3.3 LSH（局部敏感哈希）分桶

只计算签名还不够，n=10亿个文档，两两比较签名还是 O(n²)。

**LSH 的思想**：只比较可能相似的文档对（落在同一个"桶"里的文档）。

```python
def build_lsh_index(signatures: dict, num_bands: int = 32, rows_per_band: int = 4):
    """
    构建 LSH 索引
    total hash functions = num_bands × rows_per_band = 128
    
    如果相似度 > 阈值，两个文档很可能在至少一个 band 中落入同一桶
    阈值 ≈ (1/num_bands)^(1/rows_per_band)
    """
    threshold = (1 / num_bands) ** (1 / rows_per_band)
    print(f"相似度阈值: {threshold:.3f}")
    
    # 桶：(band_id, band_hash) → 文档列表
    buckets = {}
    
    for doc_id, sig in signatures.items():
        for band_id in range(num_bands):
            # 取这个 band 对应的签名片段
            band_sig = tuple(sig[band_id * rows_per_band: (band_id+1) * rows_per_band])
            band_hash = hash(band_sig)
            
            key = (band_id, band_hash)
            if key not in buckets:
                buckets[key] = []
            buckets[key].append(doc_id)
    
    # 找出候选相似对
    candidate_pairs = set()
    for bucket_docs in buckets.values():
        if len(bucket_docs) > 1:
            for i in range(len(bucket_docs)):
                for j in range(i+1, len(bucket_docs)):
                    candidate_pairs.add((bucket_docs[i], bucket_docs[j]))
    
    return candidate_pairs
```

### 3.4 完整去重流水线

```python
def dedup_corpus(documents: list, similarity_threshold: float = 0.8) -> list:
    """
    对语料库进行近似去重
    
    Returns:
        去重后保留的文档列表
    """
    print(f"原始文档数: {len(documents)}")
    
    # 1. 计算所有文档的 MinHash 签名
    print("计算 MinHash 签名...")
    signatures = {}
    for i, doc in enumerate(documents):
        ngrams = get_ngrams(doc['text'])
        if len(ngrams) > 0:
            signatures[i] = minhash_signature(ngrams)
    
    # 2. 构建 LSH 索引，找候选相似对
    print("构建 LSH 索引...")
    candidate_pairs = build_lsh_index(signatures)
    print(f"候选对数量: {len(candidate_pairs)}")
    
    # 3. 精确验证候选对（可选，但 LSH 可能有误判）
    duplicate_pairs = []
    for i, j in candidate_pairs:
        sim = estimate_jaccard(signatures[i], signatures[j])
        if sim >= similarity_threshold:
            duplicate_pairs.append((i, j))
    
    # 4. 构建连通分量，每个连通分量只保留一个
    # （Union-Find 算法）
    parent = list(range(len(documents)))
    
    def find(x):
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]
    
    def union(x, y):
        parent[find(x)] = find(y)
    
    for i, j in duplicate_pairs:
        union(i, j)
    
    # 每个连通分量保留索引最小的文档
    keep = set()
    for i in range(len(documents)):
        if i in signatures:  # 有签名的文档才考虑
            root = find(i)
            if root not in keep:
                keep.add(root)
    
    deduplicated = [documents[i] for i in sorted(keep)]
    print(f"去重后文档数: {len(deduplicated)} ({100*len(deduplicated)/len(documents):.1f}%)")
    
    return deduplicated
```

---

## 4. 面试题

**Q：MinHash 和 LSH 分别解决什么问题？它们如何配合使用？**

A：
- **MinHash** 解决"如何用短签名近似表示集合相似度"：通过多个哈希函数的最小值，压缩集合为固定长度签名，使得签名相同比例 ≈ Jaccard 相似度
- **LSH** 解决"如何高效找到相似对而不做全量比较"：通过分 band 哈希，确保相似度高的文档对有高概率落入同一桶，只比较同桶文档

两者配合：MinHash 生成签名 → LSH 筛选候选对 → （可选）精确验证 → 合并重复文档

**Q：为什么不直接用 SHA 哈希精确去重？**

A：精确去重（相同哈希）只能找到完全相同的文档。但实际中，同一内容可能被改写（换标题、修改几个词、重新排版），Jaccard 相似度很高但哈希完全不同。MinHash 近似去重可以发现这类"近似重复"，更彻底地清除冗余内容。

**→ 下一章：[模型评估与基准测试](../14_模型评估与基准测试/README.md)**
