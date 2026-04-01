"""
玩家模块
"""
from typing import List, Optional
from guandan.card import Card, Rank
from guandan.hand_type import HandType


class Player:
    """掼蛋玩家"""

    def __init__(self, player_id: int, name: str, team: int):
        self.player_id = player_id
        self.name = name
        self.team = team  # 0 or 1
        self.hand: List[Card] = []
        self.finish_order: int = 0
        self.is_finished: bool = False

    def receive_cards(self, cards: List[Card]):
        self.hand = cards
        self.sort_hand(Rank.TWO)

    def sort_hand(self, level_rank: Rank):
        self.hand.sort(key=lambda c: (c.game_rank(level_rank), c.suit))

    def play_cards(self, cards: List[Card]):
        """从手牌中打出指定牌"""
        for card in cards:
            for i, hc in enumerate(self.hand):
                if hc.rank == card.rank and hc.suit == card.suit:
                    self.hand.pop(i)
                    break
        if not self.hand:
            self.is_finished = True

    @property
    def hand_size(self) -> int:
        return len(self.hand)

    def hand_display(self, level_rank: Rank) -> str:
        self.sort_hand(level_rank)
        return " ".join(repr(c) for c in self.hand)

    def __repr__(self):
        return f"Player({self.name}, team={self.team}, cards={self.hand_size})"
