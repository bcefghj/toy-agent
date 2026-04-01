# 🃏 Blackjack Agent - 智能21点AI代理

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

一个基于多种AI策略的21点（Blackjack）智能代理，包含完整的赌场规则模拟、策略引擎和统计分析系统。

## 📋 目录

- [特性](#-特性)
- [项目结构](#-项目结构)
- [快速开始](#-快速开始)
- [策略详解](#-策略详解)
- [实战结果](#-实战结果)
- [API文档](#-api文档)
- [参考资料](#-参考资料)

## ✨ 特性

- **完整赌场规则**: 多副牌靴、分牌、加倍、投降、保险、Blackjack 3:2赔率
- **4种AI策略**:
  - 🎲 随机策略（基线对照）
  - 📖 基本策略（Basic Strategy）- 业界标准最优打法
  - 🧮 Hi-Lo算牌策略 - 含Illustrious 18偏离
  - 🤖 蒙特卡洛强化学习策略
- **高性能模拟**: ~60,000局/秒
- **详细统计**: 胜率、ROI、庄家优势、连胜/连输、余额曲线
- **模块化设计**: 易于扩展新策略

## 📁 项目结构

```
blackjack-agent/
├── blackjack_agent/           # 核心代码
│   ├── __init__.py           # 包入口
│   ├── card.py               # 牌、牌组、牌靴
│   ├── hand.py               # 手牌逻辑
│   ├── game.py               # 游戏引擎
│   ├── strategies.py         # AI策略集合
│   ├── simulator.py          # 大规模模拟器
│   ├── trainer.py            # MC策略训练器
│   └── stats.py              # 统计分析
├── examples/                  # 示例脚本
│   ├── demo_quick.py         # 快速策略对比
│   ├── demo_interactive.py   # 交互式实战演示
│   ├── demo_battle.py        # 多策略大规模对决
│   ├── generate_results.py   # 生成结果报告
│   └── generate_interactive_log.py  # 生成详细对局记录
├── tests/                     # 测试
│   └── test_core.py          # 核心单元测试
├── docs/                      # 文档和报告
│   ├── battle_report.txt     # 策略对决报告
│   ├── battle_results.json   # 结果数据(JSON)
│   └── interactive_log.txt   # 详细对局记录
├── requirements.txt
├── LICENSE
└── README.md
```

## 🚀 快速开始

### 安装

```bash
git clone https://github.com/bcefghj/blackjack-agent.git
cd blackjack-agent
pip install -r requirements.txt
```

### 运行测试

```bash
python tests/test_core.py
```

### 快速对比

```bash
python examples/demo_quick.py
```

### 实战演示

```bash
python examples/demo_interactive.py
```

### 在代码中使用

```python
from blackjack_agent import BlackjackGame, Simulator, HiLoCountingStrategy

strategy = HiLoCountingStrategy()
game = BlackjackGame(num_decks=6)
sim = Simulator(game)

stats = sim.run(strategy, num_rounds=50000, initial_balance=100000)
print(stats.summary())
```

## 📖 策略详解

### 1. 基本策略 (Basic Strategy)

基于数百万次模拟计算的最优打法表，能将庄家优势降到约 **0.5%**。

核心决策原则：
- **硬手 17+**: 停牌
- **硬手 11**: 对非A加倍
- **硬手 12-16**: 庄家2-6停牌，7-A要牌（"庄弱停，庄强拼"）
- **A,A / 8,8**: 永远分牌
- **10,10**: 永远不分

### 2. Hi-Lo 算牌策略

在基本策略上叠加Hi-Lo计数系统：

| 牌面 | 2-6 | 7-9 | 10-A |
|------|-----|-----|------|
| 计数 | +1  | 0   | -1   |

**真实计数** = 累计计数 ÷ 剩余牌副数

根据真实计数调整策略：
- **TC ≤ 1**: 最小注
- **TC 2**: 2倍注
- **TC 3**: 4倍注
- **TC 4**: 8倍注
- **TC 5+**: 12倍注

还包含 **Illustrious 18** 核心偏离，如：
- 16 vs 10: TC ≥ 0 时站牌（正常要牌）
- 15 vs 10: TC ≥ 4 时站牌
- 12 vs 3: TC ≥ 2 时站牌

### 3. 蒙特卡洛强化学习

通过 First-Visit Monte Carlo 方法，从大量模拟中学习最优策略。状态空间定义：
- 玩家点数 (4-21)
- 是否软手 (True/False)
- 庄家明牌 (2-11)
- 是否对子 (True/False)

## 📊 实战结果

### 50,000局策略对决 (2026-03-31)

| 排名 | 策略 | 胜率 | ROI | 总盈亏 |
|------|------|------|-----|--------|
| 🥇 | Hi-Lo算牌 | 42.7% | **+1.47%** | +$17,160 |
| 🥈 | 基本策略 | 42.4% | -0.46% | -$2,595 |
| 🥉 | 随机策略 | 31.3% | -31.92% | -$211,465 |

### 关键发现

1. **随机策略**表现最差（庄家优势约32%），证明21点不是纯靠运气
2. **基本策略**将庄家优势降至约0.5%，接近理论最优值
3. **Hi-Lo算牌**成功反超庄家，实现正收益（ROI +1.47%）
4. 算牌的优势主要来自**在有利时机加大投注**

### 实战截图

**快速对比结果:**
```
🃏 21点Agent快速对比 (各 10,000 局)
=======================================================
策略                 胜率        ROI             盈亏       庄家优势
-------------------------------------------------------
随机策略            31.9%    -30.35% $     -40,235    +30.35%
基本策略            41.5%     -1.53% $      -1,720     +1.53%
Hi-Lo算牌         42.6%     +1.99% $      +4,850     -1.99%
=======================================================
```

**详细对局过程（Hi-Lo算牌Agent）:**
```
第 25 局 | 余额: $10,090 | RC: +7 | TC: +2.1
下注: $40                          ← 真实计数高，加大投注
玩家: [2♥ 8♣] = 10
庄家: [6♠] [?]
  加倍 → [2♥ 8♣ 9♣] = 19        ← 10点对弱庄家，果断加倍
庄家翻牌: [6♠ J♥] = 16
  庄家要牌 → [6♠ J♥ 7♣] = 23
  庄家爆牌！
结果: 赢 $80                      ← 高注时获胜，收益翻倍
```

## 📚 API文档

### BlackjackGame

```python
game = BlackjackGame(
    num_decks=6,           # 牌副数
    penetration=0.75,       # 切牌深度
    min_bet=10,            # 最小注
    max_bet=500,           # 最大注
    blackjack_pays=1.5,    # BJ赔率
    dealer_hits_soft17=False,  # 庄家是否hit软17
    allow_surrender=True,  # 允许投降
    allow_double_after_split=True,  # 分牌后允许加倍
    max_splits=3,          # 最大分牌次数
)
```

### Simulator

```python
sim = Simulator(game)
stats = sim.run(
    strategy,              # AI策略实例
    num_rounds=50000,      # 模拟局数
    initial_balance=100000,# 初始资金
    verbose=False,         # 详细输出
    progress_interval=10000,# 进度显示
)
```

### 自定义策略

```python
from blackjack_agent.strategies import BaseStrategy, Action

class MyStrategy(BaseStrategy):
    def decide(self, hand, dealer_upcard, **kwargs):
        if hand.value >= 17:
            return Action.STAND
        return Action.HIT
    
    def get_bet(self, min_bet=10, max_bet=500, **kwargs):
        return min_bet
```

## 📚 参考资料

- [Wizard of Odds - Blackjack Basic Strategy](https://wizardofodds.com/games/blackjack/strategy/4-decks/)
- [Hi-Lo Card Counting System](https://www.blackjackapprenticeship.com/how-to-count-cards/)
- [Gymnasium Blackjack Tutorial](https://gymnasium.farama.org/tutorials/training_agents/blackjack_tutorial/)
- [RLCard - RL Toolkit for Card Games](https://github.com/datamllab/rlcard)
- Stanford CS229: Reinforcement Learning for Blackjack

## 📄 License

MIT License - 详见 [LICENSE](LICENSE)

## 👤 Author

- GitHub: [@bcefghj](https://github.com/bcefghj)
