"""
掼蛋牌面定义模块
"""
from enum import IntEnum, auto
from functools import total_ordering
from typing import Optional


class Suit(IntEnum):
    SPADE = 4      # ♠
    HEART = 3      # ♥
    CLUB = 2       # ♣
    DIAMOND = 1    # ♦
    JOKER = 0      # 🃏

    def symbol(self) -> str:
        return {
            Suit.SPADE: "♠", Suit.HEART: "♥",
            Suit.CLUB: "♣", Suit.DIAMOND: "♦",
            Suit.JOKER: "🃏",
        }[self]


class Rank(IntEnum):
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14
    BLACK_JOKER = 16
    RED_JOKER = 17

    def display(self) -> str:
        names = {
            2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7",
            8: "8", 9: "9", 10: "10", 11: "J", 12: "Q", 13: "K",
            14: "A", 16: "小王", 17: "大王",
        }
        return names.get(self.value, str(self.value))


@total_ordering
class Card:
    """单张牌"""

    def __init__(self, rank: Rank, suit: Suit, is_wild: bool = False):
        self.rank = rank
        self.suit = suit
        self.is_wild = is_wild
        self._effective_rank: Optional[Rank] = None
        self._effective_suit: Optional[Suit] = None

    def set_wild_as(self, rank: Rank, suit: Suit):
        """将百搭牌设置为指定牌"""
        self._effective_rank = rank
        self._effective_suit = suit

    def clear_wild(self):
        self._effective_rank = None
        self._effective_suit = None

    @property
    def effective_rank(self) -> Rank:
        if self.is_wild and self._effective_rank is not None:
            return self._effective_rank
        return self.rank

    @property
    def effective_suit(self) -> Suit:
        if self.is_wild and self._effective_suit is not None:
            return self._effective_suit
        return self.suit

    def game_rank(self, level_rank: Rank) -> int:
        """获取在当前级牌下的排序值，级牌排在A之后"""
        r = self.effective_rank
        if r == Rank.RED_JOKER:
            return 100
        if r == Rank.BLACK_JOKER:
            return 99
        if r == level_rank and r != Rank.ACE:
            return 15
        return r.value

    def is_joker(self) -> bool:
        return self.rank in (Rank.BLACK_JOKER, Rank.RED_JOKER)

    def __eq__(self, other):
        if not isinstance(other, Card):
            return NotImplemented
        return self.rank == other.rank and self.suit == other.suit

    def __lt__(self, other):
        if not isinstance(other, Card):
            return NotImplemented
        if self.rank != other.rank:
            return self.rank < other.rank
        return self.suit < other.suit

    def __hash__(self):
        return hash((self.rank, self.suit, id(self)))

    def __repr__(self):
        if self.is_joker():
            return self.rank.display()
        return f"{self.rank.display()}{self.suit.symbol()}"

    def to_dict(self) -> dict:
        return {
            "rank": self.rank.value,
            "suit": self.suit.value,
            "display": repr(self),
        }
