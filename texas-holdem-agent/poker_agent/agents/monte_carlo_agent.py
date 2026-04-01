"""
Monte Carlo simulation-based poker agent.
Uses random rollouts to estimate hand equity and makes decisions based on EV calculations.
"""

import random
from typing import List, Optional
from ..engine.game import GameState, PlayerAction, ActionType, Street
from ..engine.card import Card, Deck, Rank, Suit
from ..engine.hand_evaluator import HandEvaluator
from .base_agent import BaseAgent


class MonteCarloAgent(BaseAgent):
    """Agent that uses Monte Carlo simulations to estimate hand equity."""

    def __init__(self, name: str = "MonteCarlo", num_simulations: int = 1000,
                 aggression: float = 0.6, bluff_frequency: float = 0.1):
        super().__init__(name)
        self.num_simulations = num_simulations
        self.aggression = aggression
        self.bluff_frequency = bluff_frequency

    def decide(self, state: GameState) -> PlayerAction:
        equity = self.calculate_equity(
            state.player_hole_cards,
            state.community_cards,
            state.num_active_players - 1
        )

        to_call = state.to_call
        pot = state.pot

        if to_call > 0:
            pot_odds = to_call / (pot + to_call)
        else:
            pot_odds = 0

        return self._make_decision(state, equity, pot_odds)

    def calculate_equity(self, hole_cards: List[Card], community: List[Card],
                         num_opponents: int, simulations: Optional[int] = None) -> float:
        """Estimate win probability via Monte Carlo simulation."""
        if simulations is None:
            simulations = self.num_simulations

        wins = 0
        ties = 0
        total = 0

        known_cards = set((c.rank, c.suit) for c in hole_cards + community)
        remaining_cards = [
            Card(rank=r, suit=s)
            for s in Suit for r in Rank
            if (r, s) not in known_cards
        ]

        for _ in range(simulations):
            deck_copy = list(remaining_cards)
            random.shuffle(deck_copy)

            idx = 0
            sim_community = list(community)
            cards_needed = 5 - len(sim_community)
            sim_community.extend(deck_copy[idx:idx + cards_needed])
            idx += cards_needed

            my_hand = hole_cards + sim_community
            my_eval = HandEvaluator.evaluate(my_hand)

            i_win = True
            any_tie = False

            for _ in range(num_opponents):
                opp_hole = deck_copy[idx:idx + 2]
                idx += 2
                opp_hand = opp_hole + sim_community
                opp_eval = HandEvaluator.evaluate(opp_hand)

                if opp_eval > my_eval:
                    i_win = False
                    break
                elif opp_eval == my_eval:
                    any_tie = True

            if i_win:
                if any_tie:
                    ties += 1
                else:
                    wins += 1
            total += 1

        if total == 0:
            return 0.5
        return (wins + ties * 0.5) / total

    def _make_decision(self, state: GameState, equity: float,
                       pot_odds: float) -> PlayerAction:
        to_call = state.to_call

        # Strong hand
        if equity > 0.75:
            raise_amount = int(state.pot * (0.6 + self.aggression * 0.4)) + state.current_bet
            raise_amount = min(raise_amount, state.player_chips + state.player_current_bet)
            if raise_amount > state.current_bet and state.player_chips > to_call:
                return PlayerAction(ActionType.RAISE, raise_amount)
            if to_call > 0:
                return PlayerAction(ActionType.CALL)
            return PlayerAction(ActionType.CHECK)

        # Good hand
        if equity > 0.55:
            if to_call == 0:
                if random.random() < self.aggression:
                    bet_amount = int(state.pot * 0.5) + state.current_bet
                    bet_amount = min(bet_amount, state.player_chips + state.player_current_bet)
                    if bet_amount > state.current_bet:
                        return PlayerAction(ActionType.BET, bet_amount)
                return PlayerAction(ActionType.CHECK)

            if equity > pot_odds + 0.05:
                if random.random() < self.aggression * 0.5:
                    raise_amount = int(state.pot * 0.5) + state.current_bet
                    raise_amount = min(raise_amount, state.player_chips + state.player_current_bet)
                    if raise_amount > state.current_bet:
                        return PlayerAction(ActionType.RAISE, raise_amount)
                return PlayerAction(ActionType.CALL)
            return PlayerAction(ActionType.CALL)

        # Marginal hand
        if equity > 0.35:
            if to_call == 0:
                if random.random() < self.bluff_frequency:
                    bet_amount = int(state.pot * 0.4)
                    if bet_amount > 0:
                        return PlayerAction(ActionType.BET, bet_amount + state.current_bet)
                return PlayerAction(ActionType.CHECK)

            if equity > pot_odds:
                return PlayerAction(ActionType.CALL)
            return PlayerAction(ActionType.FOLD)

        # Weak hand
        if to_call == 0:
            if random.random() < self.bluff_frequency:
                bet_amount = int(state.pot * 0.5)
                if bet_amount > 0:
                    return PlayerAction(ActionType.BET, bet_amount + state.current_bet)
            return PlayerAction(ActionType.CHECK)

        return PlayerAction(ActionType.FOLD)
