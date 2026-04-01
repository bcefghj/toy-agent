"""
Blackjack Agent - 智能21点AI代理
================================

一个基于多种策略（基本策略、Hi-Lo算牌、蒙特卡洛强化学习）的21点AI Agent。

支持：
- 完整21点规则（分牌、加倍、投降、保险）
- 基本策略 (Basic Strategy)
- Hi-Lo 算牌系统
- 蒙特卡洛强化学习策略
- 多副牌模拟
- 详细统计分析
"""

__version__ = "1.0.0"
__author__ = "bcefghj"

from .card import Card, Deck, Shoe
from .hand import Hand
from .game import BlackjackGame
from .strategies import (
    BasicStrategy,
    HiLoCountingStrategy,
    MonteCarloStrategy,
    RandomStrategy,
)
from .simulator import Simulator
from .stats import GameStats
