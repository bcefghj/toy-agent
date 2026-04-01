"""
掼蛋 (Guandan) - 智能扑克牌Agent
A complete Guandan card game engine with AI agent.
"""

__version__ = "1.0.0"
__author__ = "bcefghj"

from guandan.card import Card, Suit, Rank
from guandan.deck import Deck
from guandan.hand_type import HandType, HandCategory
from guandan.player import Player
from guandan.game import GuandanGame
from guandan.agent import GuandanAgent

__all__ = [
    "Card", "Suit", "Rank", "Deck",
    "HandType", "HandCategory",
    "Player", "GuandanGame", "GuandanAgent",
]
