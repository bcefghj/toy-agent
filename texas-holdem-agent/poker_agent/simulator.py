"""
Game simulator that runs complete Texas Hold'em games between AI agents.
"""

from typing import List, Dict, Optional
from .engine.game import TexasHoldemGame, ActionType, Street
from .agents.base_agent import BaseAgent
from .utils.logger import GameLogger
from .utils.stats import PlayerStats


class GameSimulator:
    """Orchestrates full poker games between multiple agents."""

    def __init__(self, agents: List[BaseAgent], starting_chips: int = 10000,
                 small_blind: int = 50, big_blind: int = 100,
                 seed: Optional[int] = None, verbose: bool = True):
        self.agents = agents
        self.starting_chips = starting_chips
        self.small_blind = small_blind
        self.big_blind = big_blind
        self.seed = seed
        self.verbose = verbose
        self.logger = GameLogger()
        self.stats: Dict[str, PlayerStats] = {
            a.name: PlayerStats(name=a.name) for a in agents
        }

        players = [{'name': a.name, 'chips': starting_chips} for a in agents]
        self.game = TexasHoldemGame(
            players=players,
            small_blind=small_blind,
            big_blind=big_blind,
            seed=seed
        )

    def run_game(self, num_hands: int = 100) -> Dict[str, PlayerStats]:
        """Run a complete game for specified number of hands."""
        for hand_num in range(num_hands):
            alive = [p for p in self.game.players if p.chips > 0]
            if len(alive) < 2:
                if self.verbose:
                    print(f"\nGame over! Only {alive[0].name if alive else 'nobody'} remaining.")
                break

            result = self.game.start_hand()
            if result is None:
                break

            self._play_hand()

            winners = self.game.determine_winners()
            self._update_stats(winners)

            chip_state = {p.name: p.chips for p in self.game.players}
            self.logger.log_hand(
                self.game.hand_number,
                list(self.game.hand_log),
                winners,
                chip_state
            )

            if self.verbose:
                for line in self.game.hand_log:
                    print(line)
                print(f"\nChips: {chip_state}")
                print()

        return self.stats

    def _play_hand(self):
        """Play through all streets of a single hand."""
        streets = [Street.PREFLOP, Street.FLOP, Street.TURN, Street.RIVER]

        for street_idx, street in enumerate(streets):
            if street != Street.PREFLOP:
                remaining = self.game.remaining_players()
                if len(remaining) <= 1:
                    break
                self.game.deal_community()

            self._play_betting_round()

            remaining = self.game.remaining_players()
            if len(remaining) <= 1:
                break

    def _play_betting_round(self):
        """Execute a single betting round."""
        num_players = len(self.game.players)
        acted = set()
        last_raiser = None
        max_iterations = num_players * 4

        player_order = list(range(num_players))

        iteration = 0
        while iteration < max_iterations:
            all_acted = True
            for idx in player_order:
                player = self.game.players[idx]
                if not player.is_active or player.is_all_in:
                    continue

                valid_actions = self.game.get_valid_actions(idx)
                if not valid_actions:
                    continue

                remaining_active = [p for p in self.game.players
                                    if p.is_active and not p.is_all_in]
                if len(remaining_active) <= 1:
                    return

                if idx in acted and last_raiser != idx:
                    if player.current_bet == self.game.current_bet:
                        continue

                state = self.game.get_game_state(idx)
                agent = self.agents[idx]
                action = agent.decide(state)

                if action.action_type not in valid_actions:
                    if ActionType.CHECK in valid_actions:
                        from .engine.game import PlayerAction
                        action = PlayerAction(ActionType.CHECK)
                    elif ActionType.FOLD in valid_actions:
                        from .engine.game import PlayerAction
                        action = PlayerAction(ActionType.FOLD)
                    else:
                        continue

                # Track stats
                self._track_action(agent.name, action, self.game.street)

                prev_bet = self.game.current_bet
                self.game.apply_action(idx, action)

                if action.action_type in (ActionType.RAISE, ActionType.BET, ActionType.ALL_IN):
                    if self.game.current_bet > prev_bet:
                        last_raiser = idx
                        acted = {idx}
                        all_acted = False
                        break
                else:
                    acted.add(idx)

            else:
                if all_acted or len(acted) >= len([p for p in self.game.players
                                                    if p.is_active and not p.is_all_in]):
                    break

            iteration += 1

    def _track_action(self, name: str, action, street: Street):
        stats = self.stats[name]
        action_type = action.action_type

        if action_type == ActionType.FOLD:
            stats.folds += 1
        elif action_type == ActionType.CHECK:
            stats.checks += 1
        elif action_type == ActionType.CALL:
            stats.calls += 1
            stats.voluntary_put_in_pot += 1
        elif action_type == ActionType.BET:
            stats.bets += 1
            stats.voluntary_put_in_pot += 1
        elif action_type == ActionType.RAISE:
            stats.raises += 1
            stats.voluntary_put_in_pot += 1
            if street == Street.PREFLOP:
                stats.preflop_raises += 1
        elif action_type == ActionType.ALL_IN:
            stats.all_ins += 1
            stats.voluntary_put_in_pot += 1

    def _update_stats(self, winners: List[Dict]):
        for stats in self.stats.values():
            stats.hands_played += 1

        for w in winners:
            name = w['player']
            if name in self.stats:
                self.stats[name].hands_won += 1
                if w['amount'] > self.stats[name].biggest_pot_won:
                    self.stats[name].biggest_pot_won = w['amount']

        for p in self.game.players:
            if p.name in self.stats:
                profit = p.chips - self.starting_chips
                self.stats[p.name].total_profit = profit
                self.stats[p.name].chip_history.append(p.chips)

    def print_final_stats(self):
        print(f"\n{'='*60}")
        print("FINAL STATISTICS")
        print(f"{'='*60}")
        for name, stats in sorted(self.stats.items(),
                                   key=lambda x: x[1].total_profit, reverse=True):
            print(stats.summary())
