"""
麻将Agent - 智能国标麻将AI系统
基于向听数分析、牌效率计算和蒙特卡洛模拟的麻将决策引擎
"""

__version__ = "1.0.0"
__author__ = "bcefghj"

from mahjong_agent.tiles import Tile, TileSet
from mahjong_agent.hand import Hand
from mahjong_agent.player import Player
from mahjong_agent.game import MahjongGame
from mahjong_agent.agent import MahjongAgent
