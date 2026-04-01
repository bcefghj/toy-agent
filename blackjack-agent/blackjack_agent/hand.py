"""手牌逻辑。"""

from typing import List, Optional
from .card import Card


class Hand:
    """一手21点牌。"""

    def __init__(self):
        self.cards: List[Card] = []
        self.bet: float = 0
        self.is_split: bool = False
        self.is_doubled: bool = False
        self.is_surrendered: bool = False
        self.is_stood: bool = False

    def add_card(self, card: Card):
        self.cards.append(card)

    @property
    def value(self) -> int:
        total = sum(c.value for c in self.cards)
        aces = sum(1 for c in self.cards if c.is_ace)
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        return total

    @property
    def soft_value(self) -> int:
        """不把A当11的值。"""
        return sum(10 if c.value == 11 else c.value for c in self.cards)

    @property
    def is_soft(self) -> bool:
        """是否是软手（A作为11且不爆牌）。"""
        total_hard = sum(1 if c.is_ace else c.value for c in self.cards)
        has_ace = any(c.is_ace for c in self.cards)
        return has_ace and total_hard + 10 <= 21

    @property
    def is_blackjack(self) -> bool:
        return len(self.cards) == 2 and self.value == 21 and not self.is_split

    @property
    def is_busted(self) -> bool:
        return self.value > 21

    @property
    def is_pair(self) -> bool:
        return len(self.cards) == 2 and self.cards[0].rank == self.cards[1].rank

    @property
    def can_split(self) -> bool:
        return self.is_pair and not self.is_split

    @property
    def can_double(self) -> bool:
        return len(self.cards) == 2

    @property
    def pair_rank(self) -> Optional[str]:
        if self.is_pair:
            return self.cards[0].rank
        return None

    @property
    def is_finished(self) -> bool:
        return self.is_busted or self.is_stood or self.is_surrendered or self.value == 21

    def __str__(self) -> str:
        cards_str = " ".join(str(c) for c in self.cards)
        return f"[{cards_str}] = {self.value}"

    def __repr__(self) -> str:
        return f"Hand({self.cards}, value={self.value})"
