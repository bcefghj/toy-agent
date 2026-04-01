"""
牌组模块 - 两副牌(108张)
"""
import random
from typing import List
from guandan.card import Card, Suit, Rank


class Deck:
    """掼蛋使用两副牌，共108张"""

    def __init__(self, level_rank: Rank = Rank.TWO):
        self.level_rank = level_rank
        self.cards: List[Card] = []
        self._build()

    def _build(self):
        self.cards = []
        normal_suits = [Suit.SPADE, Suit.HEART, Suit.CLUB, Suit.DIAMOND]
        normal_ranks = [
            Rank.TWO, Rank.THREE, Rank.FOUR, Rank.FIVE, Rank.SIX,
            Rank.SEVEN, Rank.EIGHT, Rank.NINE, Rank.TEN,
            Rank.JACK, Rank.QUEEN, Rank.KING, Rank.ACE,
        ]
        for _ in range(2):
            for rank in normal_ranks:
                for suit in normal_suits:
                    is_wild = (rank == self.level_rank and suit == Suit.HEART)
                    self.cards.append(Card(rank, suit, is_wild=is_wild))
            self.cards.append(Card(Rank.BLACK_JOKER, Suit.JOKER))
            self.cards.append(Card(Rank.RED_JOKER, Suit.JOKER))

    def shuffle(self):
        random.shuffle(self.cards)

    def deal(self, num_players: int = 4) -> List[List[Card]]:
        """发牌，每人27张"""
        self.shuffle()
        hands = [[] for _ in range(num_players)]
        for i, card in enumerate(self.cards):
            hands[i % num_players].append(card)
        return hands
