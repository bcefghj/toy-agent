#!/usr/bin/env python3
"""
🃏 21点Agent交互式实战演示
==========================

模拟10局详细对局过程，展示AI Agent的决策逻辑。
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blackjack_agent import (
    BlackjackGame,
    BasicStrategy,
    HiLoCountingStrategy,
)


def main():
    print("=" * 50)
    print("🃏  21点 AI Agent 实战演示（详细过程）")
    print("=" * 50)
    print("策略: Hi-Lo 算牌策略")
    print("规则: 6副牌, 庄家站软17")
    print("=" * 50)

    strategy = HiLoCountingStrategy()
    game = BlackjackGame()
    game.add_observer(strategy)

    balance = 10000
    num_rounds = 20

    for i in range(1, num_rounds + 1):
        print(f"\n{'─' * 50}")
        print(f"第 {i} 局 | 余额: ${balance:,.0f} | "
              f"计数: {strategy.running_count:+d} | "
              f"真实计数: {strategy.true_count:+.1f}")
        print(f"{'─' * 50}")

        result = game.play_round(strategy, verbose=True)
        balance += result.total_payoff

    print(f"\n{'═' * 50}")
    print(f"最终余额: ${balance:,.0f} (初始: $10,000)")
    change = balance - 10000
    print(f"盈亏: ${change:+,.0f}")
    print(f"{'═' * 50}")


if __name__ == "__main__":
    main()
