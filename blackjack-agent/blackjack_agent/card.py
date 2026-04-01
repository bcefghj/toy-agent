"""牌、牌组和牌靴的定义。"""

import random
from dataclasses import dataclass
from typing import List


SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
RANK_VALUES = {
    "A": 11, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7,
    "8": 8, "9": 9, "10": 10, "J": 10, "Q": 10, "K": 10,
}
HILO_VALUES = {
    "2": 1, "3": 1, "4": 1, "5": 1, "6": 1,
    "7": 0, "8": 0, "9": 0,
    "10": -1, "J": -1, "Q": -1, "K": -1, "A": -1,
}


@dataclass(frozen=True)
class Card:
    rank: str
    suit: str

    @property
    def value(self) -> int:
        return RANK_VALUES[self.rank]

    @property
    def hilo_value(self) -> int:
        return HILO_VALUES[self.rank]

    @property
    def is_ace(self) -> bool:
        return self.rank == "A"

    def __str__(self) -> str:
        return f"{self.rank}{self.suit}"

    def __repr__(self) -> str:
        return f"Card('{self.rank}', '{self.suit}')"


class Deck:
    """标准52张扑克牌组。"""

    def __init__(self):
        self.cards: List[Card] = [
            Card(rank, suit) for suit in SUITS for rank in RANKS
        ]

    def shuffle(self):
        random.shuffle(self.cards)

    def __len__(self) -> int:
        return len(self.cards)


class Shoe:
    """多副牌靴，模拟真实赌场。"""

    def __init__(self, num_decks: int = 6, penetration: float = 0.75):
        self.num_decks = num_decks
        self.penetration = penetration
        self.cards: List[Card] = []
        self.dealt_cards: List[Card] = []
        self.reshuffle()

    def reshuffle(self):
        self.cards = []
        for _ in range(self.num_decks):
            deck = Deck()
            self.cards.extend(deck.cards)
        random.shuffle(self.cards)
        self.dealt_cards = []

    def deal(self) -> Card:
        if not self.cards:
            self.reshuffle()
        card = self.cards.pop()
        self.dealt_cards.append(card)
        return card

    def needs_reshuffle(self) -> bool:
        total = len(self.cards) + len(self.dealt_cards)
        return len(self.dealt_cards) / total >= self.penetration if total > 0 else True

    @property
    def remaining(self) -> int:
        return len(self.cards)

    @property
    def decks_remaining(self) -> float:
        return len(self.cards) / 52.0

    def __len__(self) -> int:
        return len(self.cards)
