"""
Adaptive poker agent that combines Monte Carlo equity, opponent modeling,
and dynamic strategy adjustment. This is the most advanced agent.
"""

import random
from typing import Dict, List, Optional
from collections import defaultdict
from ..engine.game import GameState, PlayerAction, ActionType, Street
from ..engine.card import Card
from ..engine.hand_evaluator import HandEvaluator
from .base_agent import BaseAgent
from .monte_carlo_agent import MonteCarloAgent


class OpponentModel:
    """Tracks opponent tendencies to exploit patterns."""

    def __init__(self):
        self.actions: Dict[str, List[str]] = defaultdict(list)
        self.vpip_hands = 0  # voluntarily put money in pot
        self.pfr_hands = 0   # preflop raise
        self.total_hands = 0
        self.aggression_actions = 0
        self.passive_actions = 0
        self.showdown_hands = 0
        self.fold_to_raise = 0
        self.raise_faced = 0

    @property
    def vpip(self) -> float:
        return self.vpip_hands / max(1, self.total_hands)

    @property
    def pfr(self) -> float:
        return self.pfr_hands / max(1, self.total_hands)

    @property
    def aggression_factor(self) -> float:
        return self.aggression_actions / max(1, self.passive_actions)

    @property
    def fold_to_raise_pct(self) -> float:
        return self.fold_to_raise / max(1, self.raise_faced)

    def update(self, action: str, street: str):
        self.actions[street].append(action)
        if 'raise' in action.lower() or 'bet' in action.lower():
            self.aggression_actions += 1
        elif 'call' in action.lower() or 'check' in action.lower():
            self.passive_actions += 1

    def classify(self) -> str:
        """Classify opponent style: TAG, LAG, TP, LP (tight/loose, agg/passive)."""
        if self.total_hands < 5:
            return "UNKNOWN"

        is_tight = self.vpip < 0.3
        is_aggressive = self.aggression_factor > 1.5

        if is_tight and is_aggressive:
            return "TAG"  # Tight-Aggressive (strongest)
        elif not is_tight and is_aggressive:
            return "LAG"  # Loose-Aggressive
        elif is_tight and not is_aggressive:
            return "TP"   # Tight-Passive (nit)
        else:
            return "LP"   # Loose-Passive (calling station)


class AdaptiveAgent(BaseAgent):
    """
    Advanced adaptive agent combining:
    1. Monte Carlo equity calculation
    2. Opponent modeling and exploitation
    3. Position-aware play
    4. Dynamic bet sizing
    5. Balanced bluffing frequency
    """

    def __init__(self, name: str = "Adaptive-AI", num_simulations: int = 500,
                 base_aggression: float = 0.6):
        super().__init__(name)
        self.mc = MonteCarloAgent(name=f"{name}_mc", num_simulations=num_simulations)
        self.opponent_models: Dict[str, OpponentModel] = defaultdict(OpponentModel)
        self.base_aggression = base_aggression
        self.hands_played = 0

    def decide(self, state: GameState) -> PlayerAction:
        self._update_opponent_models(state)

        equity = self.mc.calculate_equity(
            state.player_hole_cards,
            state.community_cards,
            state.num_active_players - 1
        )

        position_factor = self._position_advantage(state)
        adjusted_equity = min(1.0, equity + position_factor)

        opp_adjustment = self._opponent_exploitation_adjustment(state)
        adjusted_equity = min(1.0, adjusted_equity + opp_adjustment)

        to_call = state.to_call
        pot = state.pot

        if to_call > 0:
            pot_odds = to_call / (pot + to_call)
        else:
            pot_odds = 0

        aggression = self._dynamic_aggression(state, adjusted_equity)

        return self._strategic_decision(state, adjusted_equity, pot_odds, aggression)

    def _position_advantage(self, state: GameState) -> float:
        """Late position gets a bonus for information advantage."""
        num_players = state.num_active_players
        if num_players <= 1:
            return 0
        position_ratio = state.position / max(1, num_players - 1)
        return position_ratio * 0.05

    def _opponent_exploitation_adjustment(self, state: GameState) -> float:
        """Adjust strategy based on opponent tendencies."""
        adj = 0.0
        for opp in state.opponent_info:
            model = self.opponent_models.get(opp['name'])
            if model is None or model.total_hands < 3:
                continue

            style = model.classify()
            if style == "LP":
                adj += 0.05  # value bet more against calling stations
            elif style == "TP":
                adj += 0.03  # can bluff more against tight-passive
            elif style == "LAG":
                adj -= 0.03  # tighten up against aggressive players

        return adj

    def _dynamic_aggression(self, state: GameState, equity: float) -> float:
        """Adjust aggression based on game context."""
        agg = self.base_aggression

        # More aggressive in late position
        if state.num_active_players > 0:
            pos_ratio = state.position / max(1, state.num_active_players - 1)
            agg += pos_ratio * 0.1

        # More aggressive with high equity
        if equity > 0.7:
            agg += 0.15
        elif equity < 0.4:
            agg -= 0.1

        # Adjust based on stack-to-pot ratio
        spr = state.stack_to_pot_ratio
        if spr < 3:
            agg += 0.1  # short stacked = more all-in pressure
        elif spr > 15:
            agg -= 0.05

        return max(0.1, min(0.95, agg))

    def _strategic_decision(self, state: GameState, equity: float,
                            pot_odds: float, aggression: float) -> PlayerAction:
        to_call = state.to_call
        pot = state.pot

        # Premium hand: aggressive play
        if equity > 0.8:
            return self._value_bet(state, equity, aggression, size_factor=0.8)

        # Strong hand
        if equity > 0.6:
            if to_call == 0:
                if random.random() < aggression:
                    return self._value_bet(state, equity, aggression, size_factor=0.6)
                return PlayerAction(ActionType.CHECK)

            if equity > pot_odds + 0.1:
                if random.random() < aggression * 0.6:
                    return self._value_bet(state, equity, aggression, size_factor=0.5)
                return PlayerAction(ActionType.CALL)
            return PlayerAction(ActionType.CALL)

        # Medium hand
        if equity > 0.4:
            if to_call == 0:
                # Semi-bluff with draws
                if random.random() < aggression * 0.3:
                    return self._value_bet(state, equity, aggression, size_factor=0.4)
                return PlayerAction(ActionType.CHECK)

            if equity > pot_odds:
                return PlayerAction(ActionType.CALL)

            # Implied odds consideration
            if state.stack_to_pot_ratio > 5 and equity > pot_odds * 0.8:
                return PlayerAction(ActionType.CALL)

            return PlayerAction(ActionType.FOLD)

        # Weak hand
        if to_call == 0:
            # Strategic bluff
            bluff_freq = self._calculate_bluff_frequency(state)
            if random.random() < bluff_freq:
                return self._bluff_bet(state)
            return PlayerAction(ActionType.CHECK)

        # Consider light call against aggressive opponents
        if self._should_light_call(state, equity, pot_odds):
            return PlayerAction(ActionType.CALL)

        return PlayerAction(ActionType.FOLD)

    def _value_bet(self, state: GameState, equity: float,
                   aggression: float, size_factor: float) -> PlayerAction:
        """Calculate optimal bet sizing for value."""
        pot = state.pot
        bet_size = int(pot * size_factor * (0.8 + aggression * 0.4))
        bet_size = max(state.big_blind, bet_size)

        total_bet = bet_size + state.current_bet
        total_bet = min(total_bet, state.player_chips + state.player_current_bet)

        if total_bet <= state.current_bet:
            if state.to_call > 0:
                return PlayerAction(ActionType.CALL)
            return PlayerAction(ActionType.CHECK)

        action_type = ActionType.RAISE if state.current_bet > 0 else ActionType.BET
        return PlayerAction(action_type, total_bet)

    def _bluff_bet(self, state: GameState) -> PlayerAction:
        """Execute a strategic bluff."""
        pot = state.pot
        bluff_size = int(pot * random.uniform(0.4, 0.7))
        bluff_size = max(state.big_blind, bluff_size)

        total_bet = bluff_size + state.current_bet
        total_bet = min(total_bet, state.player_chips + state.player_current_bet)

        if total_bet <= state.current_bet:
            return PlayerAction(ActionType.CHECK)

        action_type = ActionType.RAISE if state.current_bet > 0 else ActionType.BET
        return PlayerAction(action_type, total_bet)

    def _calculate_bluff_frequency(self, state: GameState) -> float:
        """Determine optimal bluff frequency based on game context."""
        base_freq = 0.1

        # Bluff more in late position
        if state.num_active_players > 0:
            pos_ratio = state.position / max(1, state.num_active_players - 1)
            base_freq += pos_ratio * 0.08

        # Bluff more against tight players
        for opp in state.opponent_info:
            model = self.opponent_models.get(opp['name'])
            if model and model.classify() in ("TP", "TAG"):
                base_freq += 0.05

        # Bluff less on wet boards (many draws possible)
        if len(state.community_cards) >= 3:
            suits = [c.suit for c in state.community_cards]
            if len(set(suits)) <= 2:
                base_freq -= 0.05

        return max(0.02, min(0.25, base_freq))

    def _should_light_call(self, state: GameState, equity: float,
                           pot_odds: float) -> bool:
        """Determine if a light call is profitable against aggressive opponents."""
        for opp in state.opponent_info:
            model = self.opponent_models.get(opp['name'])
            if model and model.aggression_factor > 2.0:
                if equity > pot_odds * 0.7:
                    return True
        return False

    def _update_opponent_models(self, state: GameState):
        for action_entry in state.action_history:
            name = action_entry.get('player', '')
            if name == self.name:
                continue
            model = self.opponent_models[name]
            model.update(action_entry.get('action', ''), action_entry.get('street', ''))

    def notify_result(self, result: dict):
        self.hands_played += 1
