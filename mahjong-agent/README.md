# 🀄 麻将Agent - 智能国标麻将AI系统

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

基于**向听数分析**、**牌效率计算**和**危险度评估**的智能麻将AI Agent。纯Python实现，零外部依赖。

## ✨ 特性

- 🎯 **高效向听数计算** - 基于34编码的递归分解算法，毫秒级响应
- 🧠 **智能决策引擎** - 综合进攻效率和防守安全的打牌策略
- 📊 **牌效率分析** - 自动计算每张牌的进张种类和枚数
- 🏆 **番种识别** - 支持国标麻将81种番种中的主要番种计算
- 🎮 **完整对局引擎** - 支持4人AI对战、吃碰杠胡完整流程
- 📝 **详细分析报告** - 输出AI决策过程和策略日志
- 🀄 **Unicode牌面** - 支持麻将Unicode字符显示

## 🚀 快速开始

### 安装

```bash
git clone https://github.com/bcefghj/mahjong-agent.git
cd mahjong-agent
```

无需安装外部依赖，Python 3.8+ 即可运行。

### 运行演示

```bash
python examples/demo_game.py
```

### 运行测试

```bash
python -m tests.test_core
```

## 📖 使用指南

### 手牌分析

```python
from mahjong_agent.tiles import Tile, TileSuit, TileSet
from mahjong_agent.hand import Hand

# 创建手牌
hand = Hand([
    Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 2), Tile(TileSuit.WAN, 3),
    Tile(TileSuit.BING, 4), Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 6),
    Tile(TileSuit.TIAO, 7), Tile(TileSuit.TIAO, 8), Tile(TileSuit.TIAO, 9),
    Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1),
    Tile(TileSuit.JIAN, 2),
])

# 向听数计算
print(f"向听数: {hand.calculate_shanten()}")  # 0 = 听牌

# 听牌分析
waiting = hand.get_waiting_tiles()
print(f"听: {TileSet.tiles_to_str(waiting)}")  # 听 发

# 打牌建议
for tile, shanten, useful in hand.get_discard_candidates()[:3]:
    print(f"打 {tile}: 向听{shanten}, 进张{len(useful)}种")
```

### AI对局

```python
from mahjong_agent.game import MahjongGame

# 创建4人AI对局
game = MahjongGame(
    player_names=["东家AI", "南家AI", "西家AI", "北家AI"],
    seed=42
)
game.setup_all_agents()
game.verbose = True

# 运行对局
result = game.play()
print(game.get_game_summary())
```

### 番种计算

```python
from mahjong_agent.scorer import MahjongScorer

scorer = MahjongScorer()
fan, fan_list = scorer.calculate_fan(hand)
print(f"总番数: {fan}")
for f in fan_list:
    print(f"  {f.name}: {f.fan}番")
```

## 🏗️ 项目结构

```
mahjong-agent/
├── mahjong_agent/          # 核心模块
│   ├── __init__.py
│   ├── tiles.py            # 牌定义（万/饼/条/风/箭/花）
│   ├── hand.py             # 手牌分析（胡牌检测/向听数/牌效率）
│   ├── player.py           # 玩家管理（吃/碰/杠/胡操作）
│   ├── agent.py            # AI决策引擎（策略/危险度/追踪器）
│   ├── scorer.py           # 番种计算器（国标81种番种）
│   └── game.py             # 对局引擎（完整4人麻将流程）
├── examples/
│   ├── demo_game.py        # 完整演示脚本
│   └── demo_output.txt     # 演示输出结果
├── tests/
│   └── test_core.py        # 单元测试
├── docs/
│   └── ALGORITHM.md        # 算法说明
├── requirements.txt
├── setup.py
├── LICENSE
└── README.md
```

## 🧮 核心算法

### 向听数计算

向听数（Shanten）表示距离听牌还需要交换几张牌：

- **-1** = 已和牌
- **0** = 听牌（一向听）
- **1** = 两向听
- ...

使用34编码压缩牌面，通过递归分解搜索最优面子+搭子+雀头组合。同时支持七对子和十三幺的特殊判断。

### AI决策策略

1. **向听数优先**：始终选择能最小化向听数的打牌方案
2. **牌效率排序**：同向听数下，选择进张种类多、剩余枚数多的方案
3. **危险度评估**：游戏后期考虑牌的安全性，避免放铳
4. **副露决策**：碰/吃不增加向听数时积极副露加速听牌

### 番种支持

支持以下主要番种等级的识别与计分：

| 番值 | 番种示例 |
|------|----------|
| 88番 | 大四喜、大三元、绿一色、九莲宝灯、十三幺 |
| 64番 | 清幺九、小四喜、小三元、字一色、四暗刻 |
| 32番 | 三杠、混幺九 |
| 24番 | 七对、清一色、全大、全中、全小 |
| 16番 | 清龙、三暗刻、全带五 |
| 12番 | 大于五、小于五、三风刻 |
| 8番  | 混一色、三色三同顺 |
| 6番  | 五门齐、碰碰和 |
| 2番  | 断幺九、门风刻、圈风刻、箭刻、门前清 |
| 1番  | 无字、一般高、喜相逢、自摸、花牌 |

## 📊 实战数据

以下是实战演示的结果样本（完整输出见 `examples/demo_output.txt`）：

### 对局示例

```
🏆 南家Agent 胡牌！ (点炮)
  和牌: 1条
  手牌: 5万 6万 7万 4饼 5饼 6饼 1条 1条 1条 东风 东风 白 白 白
  番数: 11番
    • 五门齐: 6番
    • 箭刻: 2番 白刻
    • 门前清: 2番
    • 花牌: 1番
```

### 多局统计 (10局)

```
东家Agent: 胜3局 (30.0%) 平均分: +5.0
南家Agent: 胜0局 ( 0.0%) 平均分: -3.2
西家Agent: 胜1局 (10.0%) 平均分: -3.1
北家Agent: 胜2局 (20.0%) 平均分: +1.3
```

## 🔬 技术参考

- [Suphx: Mastering Mahjong with Deep Reinforcement Learning (Microsoft Research)](https://www.microsoft.com/en-us/research/project/suphx-mastering-mahjong-with-deep-reinforcement-learning/)
- [Calculating Shanten in Mahjong (ezyang)](https://blog.ezyang.com/2014/04/calculating-shanten-in-mahjong/)
- [国标麻将番种列表 (Wikipedia)](https://zh.wikipedia.org/wiki/国标麻将番种列表)

## 📄 License

MIT License - 详见 [LICENSE](LICENSE)

## 👤 作者

**bcefghj** - [GitHub](https://github.com/bcefghj)
