# 🃏 Texas Hold'em AI Agent | 德州扑克AI智能体

<p align="center">
  <strong>A sophisticated Texas Hold'em Poker AI using Monte Carlo simulation, opponent modeling, and adaptive strategy</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue" alt="Python Version">
  <img src="https://img.shields.io/badge/Dependencies-None-green" alt="No Dependencies">
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License">
</p>

---

## 项目简介

这是一个完全用 Python 实现的德州扑克 AI 智能体，**零外部依赖**，仅使用 Python 标准库。包含完整的游戏引擎、多种 AI 策略、蒙特卡洛胜率模拟和对手建模系统。

### 核心特性

| 特性 | 说明 |
|------|------|
| **蒙特卡洛模拟** | 通过数千次随机模拟计算手牌胜率 (equity) |
| **自适应策略** | 根据对手风格动态调整打法 |
| **对手建模** | 追踪 VPIP、PFR、Aggression Factor 等指标，识别对手类型 |
| **位置感知** | 利用位置优势调整策略 |
| **动态下注** | 根据底池赔率、SPR 和手牌强度智能调整下注大小 |
| **平衡诈唬** | 根据牌面纹理和对手特征计算最优诈唬频率 |

## 项目结构

```
texas-holdem-agent/
├── poker_agent/
│   ├── engine/            # 游戏引擎
│   │   ├── card.py        # 牌和牌组
│   │   ├── hand_evaluator.py  # 手牌评估器
│   │   └── game.py        # 游戏流程管理
│   ├── agents/            # AI 智能体
│   │   ├── base_agent.py      # 基类
│   │   ├── rule_based_agent.py    # 规则策略 (TAG/LAG)
│   │   ├── monte_carlo_agent.py   # 蒙特卡洛策略
│   │   └── adaptive_agent.py      # 自适应策略 (最强)
│   ├── utils/             # 工具模块
│   │   ├── logger.py      # 日志记录
│   │   └── stats.py       # 统计分析
│   └── simulator.py       # 游戏模拟器
├── examples/              # 演示脚本
│   ├── battle_demo.py     # AI 对战演示
│   └── hand_analysis.py   # 手牌分析演示
├── docs/                  # 文档与输出
│   ├── battle_demo_output.txt
│   └── hand_analysis_output.txt
├── tests/                 # 测试
├── setup.py
├── LICENSE
└── README.md
```

## 快速开始

### 安装

```bash
git clone https://github.com/bcefghj/texas-holdem-agent.git
cd texas-holdem-agent
```

无需安装任何依赖 — 纯 Python 标准库实现！

### 运行演示

```bash
# 手牌分析 - 计算各种场景的胜率
python examples/hand_analysis.py

# AI 对战 - 观看不同策略的 AI 互相对战
python examples/battle_demo.py
```

### 在代码中使用

```python
from poker_agent.agents import AdaptiveAgent, MonteCarloAgent
from poker_agent.simulator import GameSimulator

# 创建 AI 玩家
agents = [
    AdaptiveAgent(name="Player-1", num_simulations=500),
    MonteCarloAgent(name="Player-2", num_simulations=500),
]

# 运行对局
sim = GameSimulator(agents=agents, starting_chips=10000)
stats = sim.run_game(num_hands=100)
sim.print_final_stats()
```

---

## AI 策略详解

### 1. Rule-Based Agent (规则策略)

基于手牌强度表和位置的传统策略，支持两种风格：
- **TAG (Tight-Aggressive)**: 只打强牌，但打得很凶
- **LAG (Loose-Aggressive)**: 打更多的牌，积极施压

### 2. Monte Carlo Agent (蒙特卡洛策略)

通过随机模拟计算胜率 (equity)，基于 EV (期望值) 做出决策：
- 模拟对手可能持有的手牌
- 随机发出剩余公共牌
- 统计胜率并与底池赔率比较

### 3. Adaptive Agent (自适应策略) ⭐

最先进的策略，结合多种技术：
- **蒙特卡洛胜率计算** — 精确评估手牌价值
- **对手建模** — 追踪每个对手的 VPIP/PFR/AF，自动分类 (TAG/LAG/TP/LP)
- **动态攻击性** — 根据位置、筹码深度、对手风格调整
- **平衡诈唬** — 在合适的场景以最优频率诈唬
- **隐含赔率** — 考虑深筹码时的额外收益

---

## 实战结果展示

### 手牌胜率分析

| 手牌 | 对手数 | 胜率 | 评级 |
|------|--------|------|------|
| AA (口袋A) | 1 | 85.3% | ★★★★★ |
| AKs (同花AK) | 1 | 66.2% | ★★★★☆ |
| Set (暗三条 77 on 7Kx) | 1 | 96.7% | ★★★★★ |
| Flush Draw (同花听牌) | 1 | 58.9% | ★★★☆☆ |
| OESD (两头顺听牌) | 1 | 49.7% | ★★★☆☆ |
| 72o (最差手牌) | 1 | 34.1% | ★★☆☆☆ |
| Straight (成型顺子) | 1 | 99.5% | ★★★★★ |

### 胜率随对手数变化

```
AA (Pocket Aces):
  vs 1: 85.5% ██████████████████████████████████
  vs 3: 63.1% █████████████████████████
  vs 5: 47.5% ███████████████████
  vs 8: 35.1% ██████████████

AKs (Ace-King Suited):
  vs 1: 67.3% ██████████████████████████
  vs 3: 40.2% ████████████████
  vs 5: 30.3% ████████████
  vs 8: 22.5% █████████
```

### AI 对战结果 (200手压力测试)

| Agent | 胜场数 | 胜率 | 总利润 | 场均利润 | 最大单锅 |
|-------|--------|------|--------|----------|----------|
| **Adaptive-AI** ⭐ | 74 | 51.4% | **+30,000** | +208.3 | 34,810 |
| MonteCarlo | 91 | 45.5% | -6,915 | -34.6 | 18,176 |
| TAG-Bot | 40 | 20.0% | -10,000 | -50.0 | 9,046 |
| LAG-Bot | 6 | 3.0% | -10,000 | -50.0 | 1,856 |

> **Adaptive-AI 赢得了全部三个对手的筹码**，展现了自适应策略在长期博弈中的优势。

---

## 技术原理

### 蒙特卡洛胜率计算

```
对于每次模拟:
  1. 从剩余牌堆中随机发出未知的公共牌
  2. 为每个对手随机分配两张手牌
  3. 评估所有玩家的最终手牌
  4. 记录结果 (赢/平/输)

胜率 = (赢的次数 + 平局 × 0.5) / 总模拟次数
```

### 对手分类系统

| 类型 | VPIP | Aggression | 描述 | 应对策略 |
|------|------|------------|------|----------|
| TAG | < 30% | > 1.5 | 紧凶型，最强风格 | 避免对抗，等待强牌 |
| LAG | > 30% | > 1.5 | 松凶型 | 收紧范围，利用强牌 |
| TP  | < 30% | < 1.5 | 紧弱型 | 多诈唬，施加压力 |
| LP  | > 30% | < 1.5 | 松弱型（跟注站）| 多做价值下注 |

### 决策流程

```
输入: 游戏状态 (手牌、公共牌、底池、对手行为)
  ↓
蒙特卡洛模拟 → 计算胜率 (equity)
  ↓
位置调整 → 晚位加分
  ↓
对手建模 → 根据对手类型微调
  ↓
计算动态攻击性
  ↓
策略决策:
  equity > 80% → 大额加注 (value bet)
  equity > 60% → 中等加注或跟注
  equity > 40% → 跟注或诈唬
  equity < 40% → 弃牌或战略诈唬
  ↓
输出: 最优行动 (fold/check/call/bet/raise/all-in)
```

---

## 手牌评估等级

从高到低：

| 等级 | 中文名 | 英文名 |
|------|--------|--------|
| 9 | 皇家同花顺 | Royal Flush |
| 8 | 同花顺 | Straight Flush |
| 7 | 四条 | Four of a Kind |
| 6 | 葫芦 | Full House |
| 5 | 同花 | Flush |
| 4 | 顺子 | Straight |
| 3 | 三条 | Three of a Kind |
| 2 | 两对 | Two Pair |
| 1 | 一对 | One Pair |
| 0 | 高牌 | High Card |

---

## 开发计划

- [x] 完整的德州扑克游戏引擎
- [x] 手牌评估器 (支持所有牌型)
- [x] 蒙特卡洛胜率模拟
- [x] Rule-Based AI (TAG/LAG)
- [x] Monte Carlo AI
- [x] Adaptive AI (对手建模 + 动态策略)
- [x] 多人对战模拟器
- [x] 详细统计分析
- [ ] Web UI 界面
- [ ] CFR (Counterfactual Regret Minimization) 算法
- [ ] 神经网络策略
- [ ] 人机对战模式

---

## 许可证

MIT License - 自由使用、修改和分发。

## 作者

**bcefghj** - [GitHub](https://github.com/bcefghj)

---

<p align="center">
  <sub>Built with pure Python. No external dependencies needed.</sub>
</p>
