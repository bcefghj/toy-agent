"""Player statistics tracking for analysis."""

from typing import Dict, List
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class PlayerStats:
    """Tracks detailed player statistics across multiple hands."""

    name: str
    hands_played: int = 0
    hands_won: int = 0
    total_profit: int = 0
    biggest_pot_won: int = 0
    voluntary_put_in_pot: int = 0
    preflop_raises: int = 0
    showdowns: int = 0
    showdown_wins: int = 0
    folds: int = 0
    checks: int = 0
    calls: int = 0
    bets: int = 0
    raises: int = 0
    all_ins: int = 0
    chip_history: List[int] = field(default_factory=list)

    @property
    def win_rate(self) -> float:
        return self.hands_won / max(1, self.hands_played)

    @property
    def vpip(self) -> float:
        return self.voluntary_put_in_pot / max(1, self.hands_played)

    @property
    def pfr(self) -> float:
        return self.preflop_raises / max(1, self.hands_played)

    @property
    def aggression_factor(self) -> float:
        return (self.bets + self.raises) / max(1, self.calls)

    @property
    def wtsd(self) -> float:
        """Went to Showdown percentage."""
        return self.showdowns / max(1, self.hands_played)

    @property
    def wsd(self) -> float:
        """Won at Showdown percentage."""
        return self.showdown_wins / max(1, self.showdowns)

    @property
    def avg_profit_per_hand(self) -> float:
        return self.total_profit / max(1, self.hands_played)

    def summary(self) -> str:
        return (
            f"\n{'='*50}\n"
            f"Player: {self.name}\n"
            f"{'='*50}\n"
            f"  Hands Played:     {self.hands_played}\n"
            f"  Hands Won:        {self.hands_won} ({self.win_rate:.1%})\n"
            f"  Total Profit:     {self.total_profit:+d}\n"
            f"  Avg Profit/Hand:  {self.avg_profit_per_hand:+.1f}\n"
            f"  Biggest Pot Won:  {self.biggest_pot_won}\n"
            f"  VPIP:             {self.vpip:.1%}\n"
            f"  PFR:              {self.pfr:.1%}\n"
            f"  Aggression:       {self.aggression_factor:.2f}\n"
            f"  WTSD:             {self.wtsd:.1%}\n"
            f"  W$SD:             {self.wsd:.1%}\n"
            f"  Actions: F={self.folds} Ch={self.checks} "
            f"Ca={self.calls} B={self.bets} R={self.raises} AI={self.all_ins}\n"
        )
