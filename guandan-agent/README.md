# 🃏 掼蛋 AI Agent (Guandan)

> 一个完整的掼蛋（Guandan）智能扑克牌AI Agent，包含游戏引擎、AI决策系统和实战演示。

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

## 📖 什么是掼蛋？

掼蛋（Guandan）是一种源于江苏淮安的4人合作扑克牌游戏，使用两副牌（108张），玩家两两组队，目标是先把手中27张牌出完。全国超过1亿人参与，2022年被列入全国智力运动会表演项目。

## ✨ 功能特性

- **完整游戏引擎** - 支持所有掼蛋牌型（单张、对子、三条、三带二、顺子、连对、钢板、炸弹、同花顺、天王炸）
- **智能AI Agent** - 基于规则+启发式策略的Expert级AI，包含牌力评估、出牌策略、队友配合、炸弹管理
- **记牌系统** - 自动追踪已出的牌，辅助决策
- **级别升级** - 完整的13级升级体系（2→A），支持1-2完胜/1-3胜利/1-4险胜
- **实战演示** - 4个AI自动对战，详细展示每步决策过程
- **零依赖** - 纯Python实现，无需安装任何外部包

## 🚀 快速开始

### 安装

```bash
git clone https://github.com/bcefghj/guandan-agent.git
cd guandan-agent
```

### 运行演示

```bash
# 单局对战
python examples/demo_game.py single

# 完整比赛（先到A级获胜）
python examples/demo_game.py match

# 手牌分析
python examples/demo_game.py analysis

# 详细复盘（展示AI思考过程）
python examples/detailed_replay.py

# 实战展示（生成比赛报告）
python examples/showcase_match.py
```

### 在代码中使用

```python
from guandan.game import GuandanGame

# 创建游戏
game = GuandanGame(verbose=True)
game.setup_agents(difficulty="expert")

# 进行单局
result = game.play_hand()
print(f"获胜队伍: {result['winning_team']}")

# 进行完整比赛
match = game.play_match(max_hands=20)
print(f"最终获胜: 队伍{match['winner']}")
```

## 📁 项目结构

```
guandan-agent/
├── guandan/                 # 核心包
│   ├── __init__.py         # 包入口
│   ├── card.py             # 牌面定义（花色、点数、大小王）
│   ├── deck.py             # 牌组（两副牌108张，发牌逻辑）
│   ├── hand_type.py        # 牌型识别与比较（10种牌型）
│   ├── player.py           # 玩家模块
│   ├── agent.py            # AI决策Agent（核心策略引擎）
│   └── game.py             # 游戏主引擎（对局流程控制）
├── tests/                   # 测试
│   ├── test_card.py        # 牌面测试
│   ├── test_hand_type.py   # 牌型测试
│   └── test_agent.py       # AI决策测试
├── examples/                # 演示示例
│   ├── demo_game.py        # 基础演示
│   ├── detailed_replay.py  # 详细复盘
│   └── showcase_match.py   # 实战展示
├── docs/                    # 文档
│   └── match_report.json   # 比赛报告
├── pyproject.toml          # 项目配置
├── requirements.txt        # 依赖
├── LICENSE                 # MIT协议
└── README.md               # 说明文档
```

## 🎮 实战展示

以下是一场完整的AI对战记录（4个Expert级AI）：

### 比赛设置

| 项目 | 内容 |
|------|------|
| 参赛选手 | 4个Expert级AI Agent |
| 队伍0 | 南(AI-S) & 北(AI-N) |
| 队伍1 | 西(AI-W) & 东(AI-E) |
| 比赛规则 | 先到A级获胜 |

### 比赛结果

```
╔════════════════════════════════════════╗
║        📊 比赛统计报告                  ║
╚════════════════════════════════════════╝

  🏆 获胜队伍: 队伍0 (南 & 北)
  📋 总局数: 12
  📈 最终级别: 队伍0 = A, 队伍1 = 10

  📊 胜场统计:
    队伍0: 7局胜
    队伍1: 5局胜

  📊 结果类型分布:
    1-2完胜: 2次
    1-3胜利: 4次
    1-4险胜: 6次

  📊 平均每局回合数: 52.0
```

### 精彩回合示例

```
============================================================
  第 1 局  |  队伍0级别: 2  |  队伍1级别: 2
  级牌: 2
============================================================
  南(AI-S): 27张 | 炸弹:2 | 大牌:6 | 实力:强
  西(AI-W): 27张 | 炸弹:4 | 大牌:6 | 实力:强
  北(AI-N): 27张 | 炸弹:3 | 大牌:9 | 实力:强
  东(AI-E): 27张 | 炸弹:2 | 大牌:7 | 实力:强

  南(AI-S): 出三带二: 3♦ 3♦ 3♥ 4♦ 4♣   (剩余22张)
  西(AI-W): 出三带二: 8♦ 8♦ 8♣ 4♦ 4♥   (剩余22张)
  北(AI-N): 出三带二: 2♦ 2♣ 2♣ 3♣ 3♥   (剩余22张)
  东(AI-E): 出4张炸弹!: J♦ J♥ J♠ J♠    (剩余23张)
  ...
  北(AI-N): 出5张炸弹!: 5♦ 5♦ 5♣ 5♥ 5♠  (剩余17张)
  西(AI-W): 出同花顺!: 5♥ 6♥ 7♥ 8♥ 9♥   (剩余17张)
  ...

  ★ 南(AI-S) 完成出牌! 排名: 头游
  ★ 北(AI-N) 完成出牌! 排名: 二游

  本局结果: 1-2完胜! 队伍0升级+3
```

## 🧠 AI策略系统

### 策略架构

```
GuandanAgent
├── 牌力评估 (evaluate_hand_strength)
│   ├── 炸弹价值评估
│   ├── 大牌数量统计
│   ├── 百搭牌/王牌加成
│   └── 牌型组合分析
├── 自由出牌策略 (_free_play)
│   ├── 组合牌优先（顺子、连对等）
│   ├── 牌力强时打对子/大牌
│   ├── 牌力弱时出小单张
│   └── 残局特殊策略
├── 跟牌策略 (_follow_play)
│   ├── 队友出牌 → 配合/让牌
│   └── 对手出牌 → 压制/炸弹
├── 炸弹管理 (_should_use_bomb)
│   ├── 对手快出完 → 必须炸
│   ├── 自己牌力强 → 可以炸
│   └── 保守策略 → 留炸弹
└── 记牌系统 (CardTracker)
    ├── 追踪已出的牌
    └── 估算剩余炸弹数
```

### 四个难度等级

| 难度 | 进攻性 | 炸弹阈值 | 配合度 | 描述 |
|------|--------|----------|--------|------|
| Easy | 0.3 | 0.8 | 0.3 | 新手模式，较为保守 |
| Medium | 0.5 | 0.5 | 0.6 | 普通难度，均衡策略 |
| Hard | 0.7 | 0.3 | 0.85 | 高级难度，较为激进 |
| Expert | 0.85 | 0.15 | 0.95 | 专家模式，积极进攻+高度配合 |

## 🃏 掼蛋规则速查

### 牌型一览

| 牌型 | 描述 | 示例 |
|------|------|------|
| 单张 | 单张牌 | 9♠ |
| 对子 | 两张相同 | 5♦ 5♣ |
| 三条 | 三张相同 | 6♠ 6♥ 6♦ |
| 三带二 | 三条+对子 | 9♠ 9♥ 9♦ J♥ J♣ |
| 顺子 | 5张连续 | 8♥ 9♠ 10♣ J♥ Q♦ |
| 连对(木板) | 3个连续对子 | 2♠ 2♥ 3♠ 3♣ 4♣ 4♦ |
| 钢板 | 2个连续三条 | 3♥ 3♠ 3♣ 4♣ 4♦ 4♥ |
| 炸弹 | 4张及以上同点数 | 4♠ 4♥ 4♣ 4♦ |
| 同花顺 | 5张同花色连续 | 10♠ J♠ Q♠ K♠ A♠ |
| 天王炸 | 4张大小王 | 🃏🃏🃏🃏 |

### 炸弹大小

天王炸 > 同花顺 > 6张炸弹 > 5张炸弹 > 4张炸弹

### 升级规则

| 结果 | 升级数 |
|------|--------|
| 1-2完胜（队友包揽前两名）| +3级 |
| 1-3胜利（队友获得第一和第三）| +2级 |
| 1-4险胜（队友获得第一但另一人垫底）| +1级 |

## 🧪 运行测试

```bash
# 运行所有测试
python tests/test_card.py
python tests/test_hand_type.py
python tests/test_agent.py

# 使用pytest（需安装）
pip install pytest
pytest tests/ -v
```

## 🔮 未来计划

- [ ] 深度强化学习训练（类似AlphaZero方法）
- [ ] Web界面（人机对战）
- [ ] 蒙特卡洛树搜索优化
- [ ] 联网对战功能
- [ ] 移动端适配
- [ ] 贡牌/还牌规则
- [ ] 更精细的配合策略

## 📄 协议

MIT License - 详见 [LICENSE](LICENSE)

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

*掼蛋，一种源于江苏淮安的智力运动，全国超1亿人参与。此项目旨在用AI技术探索这一传统博弈游戏。*
