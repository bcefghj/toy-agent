# 第12章：数据工程——爬取、清洗与过滤

> **本章目标：** 理解大模型训练数据的来源和处理流程，实现 Common Crawl 数据的解析和基础过滤，这是 CS336 作业4的第一部分。

---

## 1. 大模型的数据来源

| 数据来源 | 例子 | 特点 |
|---------|------|------|
| **网页数据** | Common Crawl | 量大（PB级），质量参差不齐 |
| **书籍** | Project Gutenberg, Books3 | 质量高，长文本 |
| **代码** | GitHub | 结构化，适合代码能力 |
| **学术论文** | arXiv, PubMed | 专业知识 |
| **百科** | Wikipedia | 高质量，覆盖广 |
| **对话** | Reddit, StackOverflow | 自然对话风格 |

**Common Crawl** 是最重要的数据来源之一：
- 每月爬取互联网约 3-4PB 原始数据
- 免费开放下载
- 包含 WARC（原始网页）、WAT（元数据）、WET（纯文本）格式

---

## 2. WET 文件处理

CS336 作业4从 WET 文件（已提取的纯文本）开始处理：

```python
import gzip
from warcio.archiveiterator import ArchiveIterator
from typing import Iterator, Tuple

def parse_wet_file(wet_path: str) -> Iterator[Tuple[str, str]]:
    """
    解析 WET 文件，提取 URL 和文本内容
    
    WET 格式：每条记录包含
    - WARC-Target-URI：原始 URL
    - Content-Type：text/plain
    - 正文：提取的文本内容
    """
    with gzip.open(wet_path, 'rb') as f:
        for record in ArchiveIterator(f):
            if record.rec_type == 'conversion':
                url = record.rec_headers.get_header('WARC-Target-URI')
                content = record.content_stream().read().decode('utf-8', errors='replace')
                if url and content:
                    yield url, content

# 使用
for url, text in parse_wet_file('CC-MAIN-2024-01.wet.gz'):
    print(f"URL: {url[:50]}")
    print(f"文本长度: {len(text)}")
    break
```

---

## 3. 数据过滤流水线

### 3.1 URL 过滤

```python
from urllib.parse import urlparse
import re

# 常见的低质量/有害域名黑名单
DOMAIN_BLACKLIST = {
    'pornhub.com', 'xvideos.com',  # 成人内容
    'spam-site.com',                # 垃圾网站
    # ... 更多
}

def filter_by_url(url: str) -> bool:
    """
    返回 True 表示保留，False 表示过滤掉
    """
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # 移除 www 前缀
        if domain.startswith('www.'):
            domain = domain[4:]
        
        # 黑名单过滤
        if domain in DOMAIN_BLACKLIST:
            return False
        
        # 过滤非 HTTP(S) 协议
        if parsed.scheme not in ('http', 'https'):
            return False
        
        return True
    except:
        return False
```

### 3.2 语言检测

```python
from langdetect import detect, LangDetectException

def filter_by_language(text: str, target_lang: str = 'en') -> bool:
    """只保留目标语言的文本"""
    if len(text) < 50:  # 太短无法可靠检测
        return False
    try:
        lang = detect(text[:1000])  # 只用前1000字符检测，节省时间
        return lang == target_lang
    except LangDetectException:
        return False
```

### 3.3 质量过滤（来自 CCNet / Gopher 规则）

```python
def quality_filter(text: str) -> bool:
    """
    基于启发式规则的质量过滤
    参考：Rae et al., 2021 (Gopher) 和 Wenzek et al., 2020 (CCNet)
    """
    lines = text.strip().split('\n')
    words = text.split()
    
    # 1. 长度过滤
    if len(words) < 50 or len(words) > 100000:
        return False
    
    # 2. 均值词长过滤（太短说明可能是乱码或符号为主）
    avg_word_len = sum(len(w) for w in words) / len(words)
    if avg_word_len < 3 or avg_word_len > 10:
        return False
    
    # 3. 行长度分布（爬虫生成的内容通常行很长或很短）
    long_line_ratio = sum(1 for l in lines if len(l) > 1000) / max(len(lines), 1)
    if long_line_ratio > 0.3:
        return False
    
    # 4. 字母占比（过少说明主要是数字/符号）
    alpha_ratio = sum(c.isalpha() for c in text) / max(len(text), 1)
    if alpha_ratio < 0.6:
        return False
    
    # 5. 重复 n-gram 比例（大量重复内容=垃圾内容）
    top_ngrams_ratio = compute_top_ngram_ratio(words, n=2, k=10)
    if top_ngrams_ratio > 0.2:  # 出现最多的10个bigram占比超过20%
        return False
    
    # 6. 停用词检测（英文文本应该有常见停用词）
    stopwords = {'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have'}
    word_set = set(w.lower() for w in words)
    if len(word_set & stopwords) < 2:
        return False
    
    return True

def compute_top_ngram_ratio(words, n, k):
    """计算出现最多的 k 个 n-gram 占总 n-gram 的比例"""
    from collections import Counter
    ngrams = [tuple(words[i:i+n]) for i in range(len(words)-n+1)]
    if not ngrams:
        return 0
    counts = Counter(ngrams)
    top_k_count = sum(v for _, v in counts.most_common(k))
    return top_k_count / len(ngrams)
```

### 3.4 有害内容过滤

```python
# 简单的关键词列表过滤（实际使用更复杂的模型）
with open('toxic_keywords.txt') as f:
    TOXIC_KEYWORDS = set(line.strip().lower() for line in f)

def filter_toxic_content(text: str) -> bool:
    """过滤明显有害内容"""
    text_lower = text.lower()
    
    # 关键词密度检查
    word_count = len(text.split())
    toxic_count = sum(1 for kw in TOXIC_KEYWORDS if kw in text_lower)
    
    toxic_density = toxic_count / max(word_count, 1)
    return toxic_density < 0.01  # 有害词汇比例 < 1%
```

---

## 4. 完整数据处理流水线

```python
from concurrent.futures import ProcessPoolExecutor
import json

def process_wet_file(wet_path: str, output_path: str):
    """处理单个 WET 文件的完整流水线"""
    
    stats = {
        'total': 0,
        'passed_url': 0,
        'passed_lang': 0,
        'passed_quality': 0,
        'passed_toxic': 0,
    }
    
    with open(output_path, 'w') as out_f:
        for url, text in parse_wet_file(wet_path):
            stats['total'] += 1
            
            if not filter_by_url(url):
                continue
            stats['passed_url'] += 1
            
            if not filter_by_language(text):
                continue
            stats['passed_lang'] += 1
            
            if not quality_filter(text):
                continue
            stats['passed_quality'] += 1
            
            if not filter_toxic_content(text):
                continue
            stats['passed_toxic'] += 1
            
            # 写入保留的文档
            doc = {'url': url, 'text': text}
            out_f.write(json.dumps(doc, ensure_ascii=False) + '\n')
    
    # 打印过滤统计
    print(f"总文档数: {stats['total']}")
    print(f"通过URL过滤: {stats['passed_url']} ({100*stats['passed_url']/stats['total']:.1f}%)")
    print(f"通过语言过滤: {stats['passed_lang']} ({100*stats['passed_lang']/stats['total']:.1f}%)")
    print(f"通过质量过滤: {stats['passed_quality']} ({100*stats['passed_quality']/stats['total']:.1f}%)")
    print(f"通过有害内容过滤: {stats['passed_toxic']} ({100*stats['passed_toxic']/stats['total']:.1f}%)")
    
    retention_rate = stats['passed_toxic'] / max(stats['total'], 1)
    print(f"最终保留率: {100*retention_rate:.1f}%")
```

---

## 5. 面试题

**Q：数据质量和数量，哪个对模型性能更重要？**

A：质量通常比数量更重要。Phi 系列模型（微软）证明了用高质量"教科书级"合成数据训练的小模型可以超越用大量低质量数据训练的大模型。在实践中，先过滤再训练总是比直接用原始数据好。关键原则："Garbage in, garbage out"——数据决定了模型的上限。

**Q：描述你的数据处理流水线**

A（面试回答模板）："我处理 Common Crawl WET 文件，分四步：1) URL过滤，移除黑名单域名和非HTTP链接；2) 语言检测，只保留英文内容；3) 质量启发式过滤，包括文本长度、均值词长、字母占比、停用词比例、重复n-gram比例等规则；4) 有害内容关键词过滤。最终保留约15-25%的原始数据。"

**→ 下一章：[数据质量与去重](../13_数据质量与去重/README.md)**
