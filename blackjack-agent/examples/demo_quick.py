#!/usr/bin/env python3
"""
🃏 21点Agent快速演示
====================

快速运行各策略的小规模对比。
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blackjack_agent import (
    BlackjackGame,
    Simulator,
    BasicStrategy,
    HiLoCountingStrategy,
    RandomStrategy,
)


def main():
    NUM_ROUNDS = 10000

    print("🃏 21点Agent快速对比 (各 {:,} 局)".format(NUM_ROUNDS))
    print("=" * 55)

    tests = [
        ("随机策略", RandomStrategy()),
        ("基本策略", BasicStrategy()),
        ("Hi-Lo算牌", HiLoCountingStrategy()),
    ]

    print(f"{'策略':<12} {'胜率':>8} {'ROI':>10} {'盈亏':>14} {'庄家优势':>10}")
    print("-" * 55)

    for name, strategy in tests:
        game = BlackjackGame()
        sim = Simulator(game)
        stats = sim.run(strategy, num_rounds=NUM_ROUNDS, initial_balance=100000)
        print(
            f"{name:<12} "
            f"{stats.win_rate:>7.1f}% "
            f"{stats.roi:>+9.2f}% "
            f"${stats.total_payoff:>+12,.0f} "
            f"{stats.house_edge:>+9.2f}%"
        )

    print("=" * 55)


if __name__ == "__main__":
    main()
