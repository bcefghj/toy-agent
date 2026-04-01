"""Card and Deck implementation for Texas Hold'em."""

import random
from typing import List, Optional
from dataclasses import dataclass
from enum import IntEnum


class Suit(IntEnum):
    CLUBS = 0
    DIAMONDS = 1
    HEARTS = 2
    SPADES = 3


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


SUIT_SYMBOLS = {Suit.CLUBS: '♣', Suit.DIAMONDS: '♦', Suit.HEARTS: '♥', Suit.SPADES: '♠'}
SUIT_CHARS = {Suit.CLUBS: 'c', Suit.DIAMONDS: 'd', Suit.HEARTS: 'h', Suit.SPADES: 's'}
RANK_CHARS = {
    Rank.TWO: '2', Rank.THREE: '3', Rank.FOUR: '4', Rank.FIVE: '5',
    Rank.SIX: '6', Rank.SEVEN: '7', Rank.EIGHT: '8', Rank.NINE: '9',
    Rank.TEN: 'T', Rank.JACK: 'J', Rank.QUEEN: 'Q', Rank.KING: 'K', Rank.ACE: 'A'
}
CHAR_TO_RANK = {v: k for k, v in RANK_CHARS.items()}
CHAR_TO_SUIT = {v: k for k, v in SUIT_CHARS.items()}


@dataclass(frozen=True, order=True)
class Card:
    rank: Rank
    suit: Suit

    def __str__(self) -> str:
        return f"{RANK_CHARS[self.rank]}{SUIT_SYMBOLS[self.suit]}"

    def __repr__(self) -> str:
        return f"Card({RANK_CHARS[self.rank]}{SUIT_CHARS[self.suit]})"

    def short(self) -> str:
        return f"{RANK_CHARS[self.rank]}{SUIT_CHARS[self.suit]}"

    @classmethod
    def from_str(cls, s: str) -> 'Card':
        """Parse card from string like 'Ah', 'Td', '2c'."""
        rank = CHAR_TO_RANK[s[0].upper()]
        suit = CHAR_TO_SUIT[s[1].lower()]
        return cls(rank=rank, suit=suit)


class Deck:
    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)
        self.cards: List[Card] = []
        self.reset()

    def reset(self):
        self.cards = [Card(rank=r, suit=s) for s in Suit for r in Rank]
        self.rng.shuffle(self.cards)

    def deal(self, n: int = 1) -> List[Card]:
        dealt = self.cards[:n]
        self.cards = self.cards[n:]
        return dealt

    def deal_one(self) -> Card:
        return self.deal(1)[0]

    def remove(self, cards: List[Card]):
        """Remove specific cards from deck (for simulation)."""
        self.cards = [c for c in self.cards if c not in cards]

    def shuffle(self):
        self.rng.shuffle(self.cards)

    def __len__(self) -> int:
        return len(self.cards)
