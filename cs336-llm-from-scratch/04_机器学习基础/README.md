# 第04章：机器学习基础

> **本章目标：** 理解机器学习的核心概念——训练/验证/测试集划分、过拟合、正则化、优化算法，这些概念在 CS336 中处处出现。

---

## 1. 机器学习的本质

机器学习 = **用数据自动学习函数**

```
传统编程：数据 + 规则 → 输出
机器学习：数据 + 输出 → 规则（参数）
```

语言模型：给定大量文本，学习"下一个词的概率分布"这个函数。

---

## 2. 训练流程

```python
# 标准机器学习训练循环
for epoch in range(num_epochs):
    for batch in dataloader:
        # 1. 前向传播
        predictions = model(batch.inputs)
        
        # 2. 计算损失
        loss = loss_fn(predictions, batch.targets)
        
        # 3. 反向传播（计算梯度）
        optimizer.zero_grad()
        loss.backward()
        
        # 4. 更新参数
        optimizer.step()
```

---

## 3. 过拟合与欠拟合

### 3.1 概念

```
欠拟合（Underfitting）：模型太简单，连训练数据都学不好
过拟合（Overfitting）：模型把训练数据的噪声也记住了，泛化能力差
正好合适：在训练集和验证集上都表现良好
```

### 3.2 如何检测？

```python
# 监控训练集和验证集的 loss
# 如果 train_loss 持续下降但 val_loss 开始上升 → 过拟合！
train_losses = []
val_losses = []

for step in range(num_steps):
    # 训练
    train_loss = train_step(model, optimizer, train_batch)
    train_losses.append(train_loss)
    
    # 每N步评估
    if step % 500 == 0:
        val_loss = evaluate(model, val_data)
        val_losses.append(val_loss)
        print(f"Step {step}: train={train_loss:.3f}, val={val_loss:.3f}")
```

### 3.3 解决过拟合

| 方法 | 说明 | CS336 使用 |
|------|------|-----------|
| Dropout | 随机丢弃神经元 | ✅（通常 0.1） |
| Weight Decay | 惩罚大权重 | ✅（AdamW 内置） |
| 数据增强 | 增加训练数据多样性 | 数据章节 |
| 早停（Early Stopping） | 验证集 loss 不改善时停止 | ✅ |
| 更多数据 | 最根本的解决方法 | ✅ |

---

## 4. 优化算法

### 4.1 SGD（随机梯度下降）

```python
# 最简单的优化器
for param in model.parameters():
    param.data -= learning_rate * param.grad
```

### 4.2 Adam（自适应学习率）

Adam 为每个参数自适应调整学习率，训练更稳定：

```python
# Adam 核心思想（简化版）
m = 0  # 一阶矩（梯度的移动平均）
v = 0  # 二阶矩（梯度平方的移动平均）
for step in range(num_steps):
    g = compute_gradient()
    m = 0.9 * m + 0.1 * g        # 跟踪梯度方向
    v = 0.999 * v + 0.001 * g**2  # 跟踪梯度幅度
    # 用 v 自适应调整步长：梯度大的方向步长小，梯度小的方向步长大
    param -= lr * m / (sqrt(v) + eps)
```

### 4.3 学习率（LR）的重要性

```
LR 太大：训练不稳定，loss 震荡
LR 太小：训练极慢
LR 需要随训练进展调整（Learning Rate Schedule）
```

CS336 使用 **Cosine Annealing with Warmup**（见第08章）。

---

## 5. 批归一化 vs 层归一化

CS336 使用 LayerNorm / RMSNorm（而不是 BatchNorm），原因：

| | BatchNorm | LayerNorm |
|--|-----------|-----------|
| 归一化维度 | 沿 batch 维度 | 沿 feature 维度 |
| 适合场景 | CNN、图像 | NLP、序列模型 |
| 推理 batch size=1 | 有问题 | 没问题 |

---

## 面试题

**Q：训练 loss 下降但验证集 loss 上升，应该怎么办？**

A：这是过拟合的典型表现。解决方法按优先级：1) 增加训练数据（最根本）；2) 增大 weight decay 正则化强度；3) 减小模型规模；4) 增大 dropout 比例；5) 使用早停。对于语言模型，通常增加更多高质量训练数据效果最显著。

**→ 下一章：[深度学习与PyTorch入门](../05_深度学习与PyTorch入门/README.md)**
