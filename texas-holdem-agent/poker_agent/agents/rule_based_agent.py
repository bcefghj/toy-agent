"""
Rule-based poker agent using hand strength heuristics and position awareness.
Implements a TAG (Tight-Aggressive) playing style.
"""

import random
from typing import List
from ..engine.game import GameState, PlayerAction, ActionType, Street
from ..engine.card import Card, Rank
from .base_agent import BaseAgent


class RuleBasedAgent(BaseAgent):
    """A rule-based agent that uses hand strength tables and pot odds."""

    def __init__(self, name: str = "RuleBot", aggression: float = 0.5,
                 tightness: float = 0.5):
        super().__init__(name)
        self.aggression = aggression  # 0=passive, 1=aggressive
        self.tightness = tightness    # 0=loose, 1=tight

    def decide(self, state: GameState) -> PlayerAction:
        if state.street == Street.PREFLOP:
            return self._preflop_decision(state)
        return self._postflop_decision(state)

    def _preflop_decision(self, state: GameState) -> PlayerAction:
        cards = state.player_hole_cards
        strength = self._preflop_hand_strength(cards)

        threshold = 0.3 + (self.tightness * 0.4)

        if strength < threshold * 0.5:
            return PlayerAction(ActionType.FOLD)

        if strength < threshold:
            if state.to_call == 0:
                return PlayerAction(ActionType.CHECK)
            if state.to_call <= state.big_blind and random.random() < 0.3:
                return PlayerAction(ActionType.CALL)
            return PlayerAction(ActionType.FOLD)

        if strength > 0.85:
            raise_amount = state.pot + state.current_bet + state.big_blind * 3
            raise_amount = min(raise_amount, state.player_chips + state.player_current_bet)
            if raise_amount > state.current_bet:
                return PlayerAction(ActionType.RAISE, raise_amount)
            return PlayerAction(ActionType.CALL)

        if strength > 0.65:
            if random.random() < self.aggression:
                raise_amount = state.current_bet + state.big_blind * 2
                raise_amount = min(raise_amount, state.player_chips + state.player_current_bet)
                if raise_amount > state.current_bet:
                    return PlayerAction(ActionType.RAISE, raise_amount)
            return PlayerAction(ActionType.CALL)

        if state.to_call <= state.big_blind * 2:
            return PlayerAction(ActionType.CALL)

        return PlayerAction(ActionType.FOLD)

    def _postflop_decision(self, state: GameState) -> PlayerAction:
        from ..engine.hand_evaluator import HandEvaluator, HandRank

        all_cards = state.player_hole_cards + state.community_cards
        if len(all_cards) < 5:
            if state.to_call == 0:
                return PlayerAction(ActionType.CHECK)
            return PlayerAction(ActionType.FOLD)

        hand_rank, kickers = HandEvaluator.evaluate(all_cards)

        if hand_rank >= HandRank.STRAIGHT:
            if random.random() < 0.7:
                raise_amount = int(state.pot * 0.75) + state.current_bet
                raise_amount = min(raise_amount, state.player_chips + state.player_current_bet)
                if raise_amount > state.current_bet:
                    return PlayerAction(ActionType.RAISE, raise_amount)
            return PlayerAction(ActionType.CALL)

        if hand_rank >= HandRank.TWO_PAIR:
            if state.to_call <= state.pot * 0.5:
                if random.random() < self.aggression:
                    raise_amount = int(state.pot * 0.5) + state.current_bet
                    raise_amount = min(raise_amount, state.player_chips + state.player_current_bet)
                    if raise_amount > state.current_bet:
                        return PlayerAction(ActionType.RAISE, raise_amount)
                return PlayerAction(ActionType.CALL)
            return PlayerAction(ActionType.CALL)

        if hand_rank >= HandRank.ONE_PAIR:
            if state.to_call == 0:
                if random.random() < self.aggression * 0.5:
                    bet_amount = int(state.pot * 0.4) + state.current_bet
                    bet_amount = min(bet_amount, state.player_chips + state.player_current_bet)
                    if bet_amount > state.current_bet:
                        return PlayerAction(ActionType.BET, bet_amount)
                return PlayerAction(ActionType.CHECK)
            if state.to_call <= state.pot * 0.4:
                return PlayerAction(ActionType.CALL)
            return PlayerAction(ActionType.FOLD)

        has_draw = self._check_draw(state)
        if has_draw and state.to_call <= state.pot * 0.3:
            return PlayerAction(ActionType.CALL)

        if state.to_call == 0:
            if random.random() < self.aggression * 0.2:
                bluff_amount = int(state.pot * 0.4)
                if bluff_amount > 0:
                    return PlayerAction(ActionType.BET, bluff_amount + state.current_bet)
            return PlayerAction(ActionType.CHECK)

        return PlayerAction(ActionType.FOLD)

    def _preflop_hand_strength(self, cards: List[Card]) -> float:
        r1, r2 = sorted([c.rank for c in cards], reverse=True)
        suited = cards[0].suit == cards[1].suit

        if r1 == r2:  # pocket pair
            return 0.5 + (int(r1) - 2) / 24.0

        gap = int(r1) - int(r2)
        base = (int(r1) + int(r2)) / 28.0
        suit_bonus = 0.06 if suited else 0.0
        gap_penalty = gap * 0.03

        # Premium hands boost
        if r1 == Rank.ACE:
            if r2 >= Rank.TEN:
                return 0.85 + suit_bonus
            if r2 >= Rank.SEVEN:
                return 0.55 + suit_bonus

        if r1 == Rank.KING and r2 >= Rank.TEN:
            return 0.75 + suit_bonus

        if r1 == Rank.QUEEN and r2 >= Rank.JACK:
            return 0.70 + suit_bonus

        # Connectors
        connector_bonus = 0.04 if gap == 1 else (0.02 if gap == 2 else 0.0)

        return max(0, min(1.0, base + suit_bonus - gap_penalty + connector_bonus))

    def _check_draw(self, state: GameState) -> bool:
        all_cards = state.player_hole_cards + state.community_cards
        suits = [c.suit for c in all_cards]
        ranks = sorted([int(c.rank) for c in all_cards])

        from collections import Counter
        suit_counts = Counter(suits)
        if any(c >= 4 for c in suit_counts.values()):
            return True  # flush draw

        unique_ranks = sorted(set(ranks))
        for i in range(len(unique_ranks) - 3):
            window = unique_ranks[i:i + 4]
            if window[-1] - window[0] <= 4:
                return True  # open-ended straight draw

        return False
