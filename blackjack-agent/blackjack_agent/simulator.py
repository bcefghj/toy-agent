"""模拟器 - 大规模模拟并收集统计数据。"""

import time
from typing import Optional

from .game import BlackjackGame
from .strategies import BaseStrategy, Action
from .stats import GameStats


class Simulator:
    """21点模拟器，支持大规模自动化模拟。"""

    def __init__(self, game: Optional[BlackjackGame] = None, **game_kwargs):
        self.game = game or BlackjackGame(**game_kwargs)

    def run(
        self,
        strategy: BaseStrategy,
        num_rounds: int = 10000,
        initial_balance: float = 10000,
        verbose: bool = False,
        progress_interval: int = 0,
    ) -> GameStats:
        """
        运行模拟。

        Args:
            strategy: AI策略
            num_rounds: 模拟局数
            initial_balance: 初始资金
            verbose: 是否打印每局详情
            progress_interval: 进度显示间隔（0=不显示）

        Returns:
            GameStats: 统计结果
        """
        self.game.add_observer(strategy)
        stats = GameStats()
        balance = initial_balance
        stats.peak_balance = balance
        stats.min_balance = balance
        stats.balance_history.append(balance)

        start_time = time.time()

        for round_num in range(1, num_rounds + 1):
            result = self.game.play_round(strategy, verbose=verbose)

            stats.total_rounds += 1
            total_bet = sum(h.bet for h in result.player_hands)
            stats.total_wagered += total_bet
            stats.total_payoff += result.total_payoff
            balance += result.total_payoff

            # 胜负统计
            if result.total_payoff > 0:
                stats.wins += 1
                stats.streak_wins += 1
                stats.streak_losses = 0
                stats.max_win_streak = max(stats.max_win_streak, stats.streak_wins)
            elif result.total_payoff < 0:
                stats.losses += 1
                stats.streak_losses += 1
                stats.streak_wins = 0
                stats.max_loss_streak = max(stats.max_loss_streak, stats.streak_losses)
            else:
                stats.pushes += 1
                stats.streak_wins = 0
                stats.streak_losses = 0

            # 详细统计
            if result.is_blackjack and result.total_payoff > 0:
                stats.blackjacks += 1

            for i, hand in enumerate(result.player_hands):
                if hand.is_busted:
                    stats.busts += 1
                if hand.is_surrendered:
                    stats.surrenders += 1
                if hand.is_split:
                    stats.splits += 1
                if hand.is_doubled:
                    if result.payoffs[i] > 0:
                        stats.doubles_won += 1
                    elif result.payoffs[i] < 0:
                        stats.doubles_lost += 1

            # 余额追踪
            stats.peak_balance = max(stats.peak_balance, balance)
            stats.min_balance = min(stats.min_balance, balance)
            stats.balance_history.append(balance)

            if progress_interval > 0 and round_num % progress_interval == 0:
                elapsed = time.time() - start_time
                rps = round_num / elapsed if elapsed > 0 else 0
                print(
                    f"  [{round_num:>7}/{num_rounds}] "
                    f"余额: ${balance:>+10,.0f}  "
                    f"胜率: {stats.win_rate:.1f}%  "
                    f"ROI: {stats.roi:>+.2f}%  "
                    f"({rps:.0f} 局/秒)"
                )

        elapsed = time.time() - start_time
        if progress_interval > 0:
            print(f"  模拟完成！耗时 {elapsed:.1f}秒，共 {num_rounds} 局")

        return stats
