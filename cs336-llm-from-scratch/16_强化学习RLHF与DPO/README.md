# 第16章：强化学习——RLHF 与 DPO

> **本章目标：** 理解 RLHF、DPO、GRPO 的原理，这是 CS336 作业5的核心内容，也是让 ChatGPT 变"聪明"的关键技术。

---

## 1. 为什么需要对齐训练？

SFT 之后的模型能回答问题，但可能：
- 给出有害/不安全的回答
- 回答不够有帮助（敷衍、废话多）
- 在推理任务上表现差

**对齐训练的目标**：让模型的输出符合人类偏好（Helpful, Harmless, Honest）。

---

## 2. RLHF（人类反馈强化学习）

### 2.1 三阶段流程

```
阶段1：SFT（监督微调）
  ↓
阶段2：训练奖励模型（Reward Model）
  - 收集人类对模型输出的偏好对：(y_chosen, y_rejected)
  - 训练 RM 预测哪个回答更好
  ↓
阶段3：PPO 强化学习
  - 用 RM 作为奖励，优化 LM 生成更高分的回答
  - 同时用 KL 散度约束，防止 LM 偏离 SFT 模型太远
```

### 2.2 奖励模型训练

```python
class RewardModel(nn.Module):
    """
    奖励模型：在 LM 基础上加一个标量输出头
    输入：(prompt, response) → 输出：标量奖励分数
    """
    def __init__(self, base_model):
        super().__init__()
        self.transformer = base_model
        self.reward_head = nn.Linear(base_model.config.d_model, 1, bias=False)
    
    def forward(self, input_ids, attention_mask=None):
        outputs = self.transformer(input_ids, attention_mask=attention_mask)
        # 取最后一个 token 的隐状态作为奖励分数
        last_hidden = outputs.last_hidden_state[:, -1, :]
        reward = self.reward_head(last_hidden).squeeze(-1)
        return reward


def train_reward_model(model: RewardModel, preference_data):
    """
    用偏好数据训练奖励模型
    preference_data: [(prompt + chosen_response, prompt + rejected_response), ...]
    
    损失函数：让 chosen 的奖励高于 rejected
    L = -log(σ(r_chosen - r_rejected))
    """
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-5)
    
    for batch in preference_data:
        chosen_ids, rejected_ids = batch
        
        r_chosen = model(chosen_ids)
        r_rejected = model(rejected_ids)
        
        # Bradley-Terry 模型：偏好概率 P(chosen > rejected) = σ(r_chosen - r_rejected)
        loss = -torch.log(torch.sigmoid(r_chosen - r_rejected)).mean()
        
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
```

### 2.3 PPO 训练（简化版）

```python
def ppo_step(policy_model, ref_model, reward_model, batch, kl_coef=0.1):
    """
    PPO 训练一步（简化版，实际实现更复杂）
    
    目标：最大化 E[r(x,y)] - kl_coef * KL(π_policy || π_ref)
    """
    prompts = batch['prompts']
    
    # 1. 用当前策略生成回答
    with torch.no_grad():
        generated = policy_model.generate(prompts)
    
    # 2. 计算奖励分数
    rewards = reward_model(prompts, generated)
    
    # 3. 计算 KL 惩罚（防止策略偏离参考模型太远）
    log_probs_policy = policy_model.log_probs(prompts, generated)
    with torch.no_grad():
        log_probs_ref = ref_model.log_probs(prompts, generated)
    
    kl_penalty = log_probs_policy - log_probs_ref
    
    # 4. 综合奖励 = 奖励分数 - KL惩罚
    total_reward = rewards - kl_coef * kl_penalty
    
    # 5. PPO 策略梯度更新（优化 policy_model）
    # ... PPO clip 目标函数
```

---

## 3. DPO（直接偏好优化）—— 更简单的替代方案

**DPO 的关键洞察**：可以绕过奖励模型，直接从偏好数据中训练！

$$\mathcal{L}_{DPO} = -\log \sigma\left(\beta \log\frac{\pi_\theta(y_w|x)}{\pi_{ref}(y_w|x)} - \beta \log\frac{\pi_\theta(y_l|x)}{\pi_{ref}(y_l|x)}\right)$$

```python
def dpo_loss(
    policy_model,
    ref_model,
    chosen_ids: torch.Tensor,    # chosen 回答的 token IDs
    rejected_ids: torch.Tensor,  # rejected 回答的 token IDs
    beta: float = 0.1,
) -> torch.Tensor:
    """
    DPO 损失函数实现
    
    数学直觉：
    - 让模型相比参考模型，更倾向于生成 chosen 而不是 rejected
    - beta 控制偏离参考模型的程度（越小越保守）
    """
    
    # 计算 policy 模型对 chosen 和 rejected 的对数概率
    log_probs_chosen_policy = compute_log_probs(policy_model, chosen_ids)
    log_probs_rejected_policy = compute_log_probs(policy_model, rejected_ids)
    
    # 计算参考模型的对数概率（冻结，不计算梯度）
    with torch.no_grad():
        log_probs_chosen_ref = compute_log_probs(ref_model, chosen_ids)
        log_probs_rejected_ref = compute_log_probs(ref_model, rejected_ids)
    
    # 计算隐式奖励差
    pi_logratios = log_probs_chosen_policy - log_probs_rejected_policy
    ref_logratios = log_probs_chosen_ref - log_probs_rejected_ref
    
    logits = beta * (pi_logratios - ref_logratios)
    
    # 损失：让 logits > 0（chosen 的奖励高于 rejected）
    loss = -F.logsigmoid(logits).mean()
    
    return loss


def compute_log_probs(model, input_ids: torch.Tensor) -> torch.Tensor:
    """计算序列的平均对数概率"""
    with torch.set_grad_enabled(model.training):
        logits = model(input_ids).logits  # (batch, seq_len, vocab_size)
    
    # 计算每个位置的对数概率
    log_probs = F.log_softmax(logits[:, :-1, :], dim=-1)
    
    # 取目标 token 的对数概率
    target_log_probs = log_probs.gather(
        dim=-1,
        index=input_ids[:, 1:].unsqueeze(-1)
    ).squeeze(-1)
    
    return target_log_probs.mean(dim=-1)  # 平均对数概率
```

---

## 4. GRPO（Group Relative Policy Optimization）

CS336 作业5实现 GRPO，这是 DeepSeek-R1 使用的算法。

### 核心思想：

对于每个问题，采样 G 个回答，用它们的相对奖励作为 advantage：

```python
def grpo_step(policy_model, ref_model, questions, verify_fn, G=8, beta=0.01):
    """
    GRPO 一步（用于可验证任务，如数学）
    
    verify_fn: 判断答案对错的函数，返回 0 或 1
    """
    
    all_losses = []
    
    for question in questions:
        # 1. 为每个问题采样 G 个回答
        responses = []
        rewards = []
        
        for _ in range(G):
            response = policy_model.generate(question, temperature=0.7)
            reward = float(verify_fn(question, response))  # 0 或 1
            responses.append(response)
            rewards.append(reward)
        
        # 2. 计算 group-relative advantage（组内相对奖励）
        rewards = torch.tensor(rewards, dtype=torch.float32)
        mean_reward = rewards.mean()
        std_reward = rewards.std() + 1e-8
        advantages = (rewards - mean_reward) / std_reward
        
        # 3. 计算每个回答的策略梯度损失（加 KL 惩罚）
        for response, advantage in zip(responses, advantages):
            log_probs = compute_log_probs(policy_model, response)
            with torch.no_grad():
                ref_log_probs = compute_log_probs(ref_model, response)
            
            # KL 惩罚
            kl = log_probs - ref_log_probs
            
            # GRPO 目标：最大化 advantage * log_prob - beta * KL
            loss = -(advantage * log_probs - beta * kl).mean()
            all_losses.append(loss)
    
    total_loss = torch.stack(all_losses).mean()
    return total_loss
```

---

## 5. RLHF vs DPO vs GRPO 对比

| | RLHF/PPO | DPO | GRPO |
|--|----------|-----|------|
| 需要奖励模型 | ✅ | ❌ | ❌（用规则验证） |
| 需要 Online 生成 | ✅ | ❌ | ✅ |
| 实现复杂度 | 高 | 低 | 中 |
| 适用场景 | 通用对话 | 通用对话 | 可验证任务（数学/代码） |
| 代表模型 | ChatGPT, Claude | Llama 2, Zephyr | DeepSeek-R1, Llama-R |

---

## 6. 面试题

**Q：DPO 和 RLHF 的本质区别是什么？**

A：RLHF 需要显式训练奖励模型，再用 PPO 优化策略，是两阶段过程。DPO 的数学推导证明，在 KL 约束下的最优策略可以直接用偏好数据表示，绕过了奖励模型。DPO 更简单稳定，但理论上假设参考模型能准确建模偏好分布，在某些场景下效果不如 RLHF。

**Q：GRPO 相比 PPO 有什么改进？**

A：PPO 需要独立的 Value 网络估计 baseline，计算复杂。GRPO 用同一个问题的多个采样回答的平均奖励作为 baseline（group relative），不需要额外的 Value 网络，更简单，且在数学等可验证任务上效果很好。这也是 DeepSeek 使用 GRPO 的原因。

**→ 下一章：[推理优化与部署](../17_推理优化与部署/README.md)**
