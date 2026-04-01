"""
High-performance hand evaluator for Texas Hold'em.
Evaluates the best 5-card hand from any combination of cards.
"""

from typing import List, Tuple
from collections import Counter
from enum import IntEnum
from .card import Card, Rank, Suit
from itertools import combinations


class HandRank(IntEnum):
    HIGH_CARD = 0
    ONE_PAIR = 1
    TWO_PAIR = 2
    THREE_OF_A_KIND = 3
    STRAIGHT = 4
    FLUSH = 5
    FULL_HOUSE = 6
    FOUR_OF_A_KIND = 7
    STRAIGHT_FLUSH = 8
    ROYAL_FLUSH = 9


HAND_RANK_NAMES = {
    HandRank.HIGH_CARD: "高牌 (High Card)",
    HandRank.ONE_PAIR: "一对 (One Pair)",
    HandRank.TWO_PAIR: "两对 (Two Pair)",
    HandRank.THREE_OF_A_KIND: "三条 (Three of a Kind)",
    HandRank.STRAIGHT: "顺子 (Straight)",
    HandRank.FLUSH: "同花 (Flush)",
    HandRank.FULL_HOUSE: "葫芦 (Full House)",
    HandRank.FOUR_OF_A_KIND: "四条 (Four of a Kind)",
    HandRank.STRAIGHT_FLUSH: "同花顺 (Straight Flush)",
    HandRank.ROYAL_FLUSH: "皇家同花顺 (Royal Flush)",
}


class HandEvaluator:
    """Evaluates poker hands and compares them."""

    @staticmethod
    def evaluate(cards: List[Card]) -> Tuple[HandRank, List[int]]:
        """
        Evaluate the best 5-card hand from given cards.
        Returns (HandRank, kickers) where kickers are used to break ties.
        Higher tuple = better hand.
        """
        if len(cards) < 5:
            raise ValueError(f"Need at least 5 cards, got {len(cards)}")

        best = None
        for combo in combinations(cards, 5):
            result = HandEvaluator._evaluate_five(list(combo))
            if best is None or result > best:
                best = result
        return best

    @staticmethod
    def _evaluate_five(cards: List[Card]) -> Tuple[HandRank, List[int]]:
        ranks = sorted([c.rank for c in cards], reverse=True)
        suits = [c.suit for c in cards]
        rank_counts = Counter(ranks)

        is_flush = len(set(suits)) == 1
        sorted_ranks = sorted(ranks, reverse=True)

        is_straight, high = HandEvaluator._check_straight(sorted_ranks)

        if is_straight and is_flush:
            if high == Rank.ACE:
                return (HandRank.ROYAL_FLUSH, [int(high)])
            return (HandRank.STRAIGHT_FLUSH, [int(high)])

        groups = sorted(rank_counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

        if groups[0][1] == 4:
            quad = groups[0][0]
            kicker = groups[1][0]
            return (HandRank.FOUR_OF_A_KIND, [int(quad), int(kicker)])

        if groups[0][1] == 3 and groups[1][1] == 2:
            triple = groups[0][0]
            pair = groups[1][0]
            return (HandRank.FULL_HOUSE, [int(triple), int(pair)])

        if is_flush:
            return (HandRank.FLUSH, [int(r) for r in sorted_ranks])

        if is_straight:
            return (HandRank.STRAIGHT, [int(high)])

        if groups[0][1] == 3:
            triple = groups[0][0]
            kickers = sorted([r for r, c in groups if c == 1], reverse=True)
            return (HandRank.THREE_OF_A_KIND, [int(triple)] + [int(k) for k in kickers])

        if groups[0][1] == 2 and groups[1][1] == 2:
            pairs = sorted([r for r, c in groups if c == 2], reverse=True)
            kicker = [r for r, c in groups if c == 1][0]
            return (HandRank.TWO_PAIR, [int(p) for p in pairs] + [int(kicker)])

        if groups[0][1] == 2:
            pair = groups[0][0]
            kickers = sorted([r for r, c in groups if c == 1], reverse=True)
            return (HandRank.ONE_PAIR, [int(pair)] + [int(k) for k in kickers])

        return (HandRank.HIGH_CARD, [int(r) for r in sorted_ranks])

    @staticmethod
    def _check_straight(sorted_ranks: List[Rank]) -> Tuple[bool, int]:
        unique = sorted(set(sorted_ranks), reverse=True)
        if len(unique) < 5:
            return False, 0

        for i in range(len(unique) - 4):
            window = unique[i:i + 5]
            if window[0] - window[4] == 4:
                return True, window[0]

        # A-2-3-4-5 wheel
        if set([Rank.ACE, Rank.TWO, Rank.THREE, Rank.FOUR, Rank.FIVE]).issubset(set(unique)):
            return True, Rank.FIVE

        return False, 0

    @staticmethod
    def hand_name(hand_rank: HandRank) -> str:
        return HAND_RANK_NAMES.get(hand_rank, "Unknown")

    @staticmethod
    def compare_hands(cards1: List[Card], cards2: List[Card]) -> int:
        """Compare two hands. Returns 1 if hand1 wins, -1 if hand2 wins, 0 for tie."""
        eval1 = HandEvaluator.evaluate(cards1)
        eval2 = HandEvaluator.evaluate(cards2)
        if eval1 > eval2:
            return 1
        elif eval1 < eval2:
            return -1
        return 0
