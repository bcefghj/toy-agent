"""
Texas Hold'em game engine - manages game flow, betting rounds, and pot management.
"""

from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass, field
from enum import Enum, auto
from .card import Card, Deck
from .hand_evaluator import HandEvaluator, HandRank


class Street(Enum):
    PREFLOP = auto()
    FLOP = auto()
    TURN = auto()
    RIVER = auto()
    SHOWDOWN = auto()


class ActionType(Enum):
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    BET = "bet"
    RAISE = "raise"
    ALL_IN = "all_in"


@dataclass
class PlayerAction:
    action_type: ActionType
    amount: int = 0

    def __str__(self):
        if self.action_type in (ActionType.BET, ActionType.RAISE, ActionType.ALL_IN):
            return f"{self.action_type.value} {self.amount}"
        return self.action_type.value


@dataclass
class Player:
    name: str
    chips: int
    hole_cards: List[Card] = field(default_factory=list)
    is_active: bool = True
    is_all_in: bool = False
    current_bet: int = 0
    total_bet_this_hand: int = 0

    def reset_for_hand(self):
        self.hole_cards = []
        self.is_active = self.chips > 0
        self.is_all_in = False
        self.current_bet = 0
        self.total_bet_this_hand = 0

    def reset_for_street(self):
        self.current_bet = 0


@dataclass
class GameState:
    """Snapshot of the game state visible to a player."""
    street: Street
    community_cards: List[Card]
    pot: int
    current_bet: int
    player_chips: int
    player_hole_cards: List[Card]
    player_current_bet: int
    num_active_players: int
    position: int
    big_blind: int
    small_blind: int
    action_history: List[Dict]
    opponent_info: List[Dict]

    @property
    def to_call(self) -> int:
        return self.current_bet - self.player_current_bet

    @property
    def pot_odds(self) -> float:
        to_call = self.to_call
        if to_call == 0:
            return float('inf')
        return self.pot / to_call

    @property
    def stack_to_pot_ratio(self) -> float:
        if self.pot == 0:
            return float('inf')
        return self.player_chips / self.pot


class TexasHoldemGame:
    """Full Texas Hold'em game engine supporting 2-10 players."""

    def __init__(self, players: List[Dict], small_blind: int = 50, big_blind: int = 100,
                 seed: Optional[int] = None):
        self.small_blind = small_blind
        self.big_blind = big_blind
        self.deck = Deck(seed=seed)
        self.players = [Player(name=p['name'], chips=p.get('chips', 10000)) for p in players]
        self.community_cards: List[Card] = []
        self.pot = 0
        self.current_bet = 0
        self.street = Street.PREFLOP
        self.dealer_pos = 0
        self.action_history: List[Dict] = []
        self.hand_number = 0
        self.hand_log: List[str] = []

    def _log(self, msg: str):
        self.hand_log.append(msg)

    def active_players(self) -> List[Player]:
        return [p for p in self.players if p.is_active and not p.is_all_in]

    def remaining_players(self) -> List[Player]:
        return [p for p in self.players if p.is_active]

    def start_hand(self):
        self.hand_number += 1
        self.hand_log = []
        self.community_cards = []
        self.pot = 0
        self.current_bet = 0
        self.street = Street.PREFLOP
        self.action_history = []
        self.deck.reset()

        for p in self.players:
            p.reset_for_hand()

        alive = [p for p in self.players if p.chips > 0]
        if len(alive) < 2:
            return None

        self._log(f"\n{'='*60}")
        self._log(f"Hand #{self.hand_number}")
        self._log(f"{'='*60}")

        self._post_blinds()
        self._deal_hole_cards()

        return True

    def _post_blinds(self):
        alive = [i for i, p in enumerate(self.players) if p.chips > 0]
        if len(alive) < 2:
            return

        dealer_actual = self.dealer_pos % len(self.players)
        # Find closest alive position at or after dealer
        dealer_in_alive = None
        for i, idx in enumerate(alive):
            if idx >= dealer_actual:
                dealer_in_alive = i
                break
        if dealer_in_alive is None:
            dealer_in_alive = 0

        sb_idx = alive[(dealer_in_alive + 1) % len(alive)]
        bb_idx = alive[(dealer_in_alive + 2) % len(alive)]

        sb_player = self.players[sb_idx]
        bb_player = self.players[bb_idx]

        sb_amount = min(self.small_blind, sb_player.chips)
        sb_player.chips -= sb_amount
        sb_player.current_bet = sb_amount
        sb_player.total_bet_this_hand = sb_amount
        self.pot += sb_amount

        bb_amount = min(self.big_blind, bb_player.chips)
        bb_player.chips -= bb_amount
        bb_player.current_bet = bb_amount
        bb_player.total_bet_this_hand = bb_amount
        self.pot += bb_amount
        self.current_bet = bb_amount

        self._log(f"{sb_player.name} posts SB: {sb_amount}")
        self._log(f"{bb_player.name} posts BB: {bb_amount}")

    def _deal_hole_cards(self):
        for p in self.players:
            if p.is_active:
                p.hole_cards = self.deck.deal(2)
                self._log(f"{p.name} dealt: {p.hole_cards[0]} {p.hole_cards[1]}")

    def deal_community(self):
        if self.street == Street.PREFLOP:
            self.street = Street.FLOP
            self.deck.deal_one()  # burn
            flop = self.deck.deal(3)
            self.community_cards.extend(flop)
            self._log(f"\n--- Flop: {' '.join(str(c) for c in flop)} ---")
        elif self.street == Street.FLOP:
            self.street = Street.TURN
            self.deck.deal_one()  # burn
            turn = self.deck.deal_one()
            self.community_cards.append(turn)
            self._log(f"\n--- Turn: {turn} ---")
        elif self.street == Street.TURN:
            self.street = Street.RIVER
            self.deck.deal_one()  # burn
            river = self.deck.deal_one()
            self.community_cards.append(river)
            self._log(f"\n--- River: {river} ---")

        self.current_bet = 0
        for p in self.players:
            p.reset_for_street()

    def get_game_state(self, player_idx: int) -> GameState:
        p = self.players[player_idx]
        opponents = []
        for i, op in enumerate(self.players):
            if i != player_idx:
                opponents.append({
                    'name': op.name,
                    'chips': op.chips,
                    'is_active': op.is_active,
                    'is_all_in': op.is_all_in,
                    'current_bet': op.current_bet,
                })

        return GameState(
            street=self.street,
            community_cards=list(self.community_cards),
            pot=self.pot,
            current_bet=self.current_bet,
            player_chips=p.chips,
            player_hole_cards=list(p.hole_cards),
            player_current_bet=p.current_bet,
            num_active_players=len(self.remaining_players()),
            position=player_idx,
            big_blind=self.big_blind,
            small_blind=self.small_blind,
            action_history=list(self.action_history),
            opponent_info=opponents,
        )

    def apply_action(self, player_idx: int, action: PlayerAction):
        p = self.players[player_idx]

        if action.action_type == ActionType.FOLD:
            p.is_active = False
            self._log(f"{p.name}: FOLD")

        elif action.action_type == ActionType.CHECK:
            self._log(f"{p.name}: CHECK")

        elif action.action_type == ActionType.CALL:
            call_amount = min(self.current_bet - p.current_bet, p.chips)
            p.chips -= call_amount
            p.current_bet += call_amount
            p.total_bet_this_hand += call_amount
            self.pot += call_amount
            if p.chips == 0:
                p.is_all_in = True
            self._log(f"{p.name}: CALL {call_amount}")

        elif action.action_type in (ActionType.BET, ActionType.RAISE):
            raise_amount = min(action.amount, p.chips)
            additional = raise_amount - p.current_bet
            if additional < 0:
                additional = 0
                raise_amount = p.current_bet
            p.chips -= additional
            p.current_bet = raise_amount
            p.total_bet_this_hand += additional
            self.pot += additional
            self.current_bet = raise_amount
            if p.chips == 0:
                p.is_all_in = True
            self._log(f"{p.name}: {'BET' if action.action_type == ActionType.BET else 'RAISE'} to {raise_amount}")

        elif action.action_type == ActionType.ALL_IN:
            all_in_amount = p.chips + p.current_bet
            additional = p.chips
            p.current_bet = all_in_amount
            p.total_bet_this_hand += additional
            self.pot += additional
            p.chips = 0
            p.is_all_in = True
            if all_in_amount > self.current_bet:
                self.current_bet = all_in_amount
            self._log(f"{p.name}: ALL-IN {all_in_amount}")

        self.action_history.append({
            'player': p.name,
            'action': str(action),
            'street': self.street.name,
            'pot': self.pot,
        })

    def determine_winners(self) -> List[Dict]:
        remaining = self.remaining_players()
        self._log(f"\n{'='*40}")
        self._log("SHOWDOWN")
        self._log(f"{'='*40}")
        self._log(f"Community: {' '.join(str(c) for c in self.community_cards)}")

        if len(remaining) == 1:
            winner = remaining[0]
            winner.chips += self.pot
            self._log(f"\n{winner.name} wins {self.pot} (others folded)")
            return [{'player': winner.name, 'amount': self.pot, 'hand': 'Others folded'}]

        results = []
        for p in remaining:
            all_cards = p.hole_cards + self.community_cards
            if len(all_cards) >= 5:
                hand_rank, kickers = HandEvaluator.evaluate(all_cards)
                results.append((p, hand_rank, kickers))
                hand_name = HandEvaluator.hand_name(hand_rank)
                self._log(f"{p.name}: {p.hole_cards[0]} {p.hole_cards[1]} -> {hand_name}")

        results.sort(key=lambda x: (x[1], x[2]), reverse=True)

        best_rank = results[0][1]
        best_kickers = results[0][2]
        winners = [r[0] for r in results if r[1] == best_rank and r[2] == best_kickers]

        share = self.pot // len(winners)
        remainder = self.pot % len(winners)

        win_results = []
        for i, w in enumerate(winners):
            amount = share + (1 if i < remainder else 0)
            w.chips += amount
            hand_name = HandEvaluator.hand_name(best_rank)
            self._log(f"\n>>> {w.name} wins {amount} with {hand_name} <<<")
            win_results.append({'player': w.name, 'amount': amount, 'hand': hand_name})

        self.dealer_pos = (self.dealer_pos + 1) % len(self.players)
        return win_results

    def get_valid_actions(self, player_idx: int) -> List[ActionType]:
        p = self.players[player_idx]
        if not p.is_active or p.is_all_in:
            return []

        actions = [ActionType.FOLD]
        to_call = self.current_bet - p.current_bet

        if to_call == 0:
            actions.append(ActionType.CHECK)
            if p.chips > 0:
                actions.append(ActionType.BET)
        else:
            if p.chips >= to_call:
                actions.append(ActionType.CALL)
            if p.chips > to_call:
                actions.append(ActionType.RAISE)

        if p.chips > 0:
            actions.append(ActionType.ALL_IN)

        return actions
