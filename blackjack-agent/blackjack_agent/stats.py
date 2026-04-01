"""统计分析模块。"""

from dataclasses import dataclass, field
from typing import List, Dict
import json


@dataclass
class GameStats:
    """游戏统计数据。"""

    total_rounds: int = 0
    wins: int = 0
    losses: int = 0
    pushes: int = 0
    blackjacks: int = 0
    busts: int = 0
    surrenders: int = 0
    doubles_won: int = 0
    doubles_lost: int = 0
    splits: int = 0
    total_wagered: float = 0
    total_payoff: float = 0
    peak_balance: float = 0
    min_balance: float = 0
    balance_history: List[float] = field(default_factory=list)
    streak_wins: int = 0
    streak_losses: int = 0
    max_win_streak: int = 0
    max_loss_streak: int = 0

    @property
    def win_rate(self) -> float:
        return self.wins / self.total_rounds * 100 if self.total_rounds > 0 else 0

    @property
    def loss_rate(self) -> float:
        return self.losses / self.total_rounds * 100 if self.total_rounds > 0 else 0

    @property
    def push_rate(self) -> float:
        return self.pushes / self.total_rounds * 100 if self.total_rounds > 0 else 0

    @property
    def blackjack_rate(self) -> float:
        return self.blackjacks / self.total_rounds * 100 if self.total_rounds > 0 else 0

    @property
    def bust_rate(self) -> float:
        return self.busts / self.total_rounds * 100 if self.total_rounds > 0 else 0

    @property
    def house_edge(self) -> float:
        return -self.total_payoff / self.total_wagered * 100 if self.total_wagered > 0 else 0

    @property
    def roi(self) -> float:
        return self.total_payoff / self.total_wagered * 100 if self.total_wagered > 0 else 0

    @property
    def avg_bet(self) -> float:
        return self.total_wagered / self.total_rounds if self.total_rounds > 0 else 0

    def summary(self) -> str:
        lines = [
            "=" * 55,
            f"{'📊 游戏统计报告':^55}",
            "=" * 55,
            f"  总局数:        {self.total_rounds:>8}",
            f"  赢:            {self.wins:>8}  ({self.win_rate:.1f}%)",
            f"  输:            {self.losses:>8}  ({self.loss_rate:.1f}%)",
            f"  平:            {self.pushes:>8}  ({self.push_rate:.1f}%)",
            "-" * 55,
            f"  21点次数:      {self.blackjacks:>8}  ({self.blackjack_rate:.1f}%)",
            f"  爆牌次数:      {self.busts:>8}  ({self.bust_rate:.1f}%)",
            f"  投降次数:      {self.surrenders:>8}",
            f"  分牌次数:      {self.splits:>8}",
            f"  加倍赢:        {self.doubles_won:>8}",
            f"  加倍输:        {self.doubles_lost:>8}",
            "-" * 55,
            f"  总下注:      ${self.total_wagered:>10,.0f}",
            f"  总盈亏:      ${self.total_payoff:>+10,.0f}",
            f"  平均下注:    ${self.avg_bet:>10,.1f}",
            f"  ROI:          {self.roi:>+9.2f}%",
            f"  庄家优势:     {self.house_edge:>+9.2f}%",
            "-" * 55,
            f"  最高余额:    ${self.peak_balance:>10,.0f}",
            f"  最低余额:    ${self.min_balance:>10,.0f}",
            f"  最长连赢:      {self.max_win_streak:>8}",
            f"  最长连输:      {self.max_loss_streak:>8}",
            "=" * 55,
        ]
        return "\n".join(lines)

    def to_dict(self) -> Dict:
        return {
            "total_rounds": self.total_rounds,
            "wins": self.wins,
            "losses": self.losses,
            "pushes": self.pushes,
            "blackjacks": self.blackjacks,
            "busts": self.busts,
            "surrenders": self.surrenders,
            "win_rate": round(self.win_rate, 2),
            "loss_rate": round(self.loss_rate, 2),
            "push_rate": round(self.push_rate, 2),
            "total_wagered": self.total_wagered,
            "total_payoff": self.total_payoff,
            "roi": round(self.roi, 2),
            "house_edge": round(self.house_edge, 2),
            "peak_balance": self.peak_balance,
            "min_balance": self.min_balance,
            "max_win_streak": self.max_win_streak,
            "max_loss_streak": self.max_loss_streak,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
