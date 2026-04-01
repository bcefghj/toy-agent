#!/usr/bin/env python3
"""
🃏 21点Agent实战对决演示
========================

运行4种策略的大规模模拟对比，展示AI Agent的实力。
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blackjack_agent import (
    BlackjackGame,
    Simulator,
    BasicStrategy,
    HiLoCountingStrategy,
    MonteCarloStrategy,
    RandomStrategy,
)
from blackjack_agent.trainer import MonteCarloTrainer


def main():
    NUM_ROUNDS = 50000
    INITIAL_BALANCE = 100000

    print("=" * 60)
    print("🃏  21点 AI Agent 策略大对决")
    print("=" * 60)
    print(f"模拟局数: {NUM_ROUNDS:,}")
    print(f"初始资金: ${INITIAL_BALANCE:,}")
    print(f"规则: 6副牌, 庄家站软17, 允许投降/加倍/分牌")
    print("=" * 60)

    strategies = {}

    # 1. 随机策略（基线）
    print("\n📌 策略 1/4: 随机策略 (基线)")
    strategies["随机策略"] = RandomStrategy()

    # 2. 基本策略
    print("📌 策略 2/4: 基本策略 (Basic Strategy)")
    strategies["基本策略"] = BasicStrategy()

    # 3. Hi-Lo算牌
    print("📌 策略 3/4: Hi-Lo 算牌策略")
    strategies["Hi-Lo算牌"] = HiLoCountingStrategy()

    # 4. 蒙特卡洛策略
    print("📌 策略 4/4: 蒙特卡洛强化学习策略")
    mc_strategy = MonteCarloStrategy(epsilon=0.05)
    trainer = MonteCarloTrainer()
    mc_strategy = trainer.train(mc_strategy, num_episodes=100000, progress_interval=25000)
    mc_strategy.epsilon = 0.0
    strategies["蒙特卡洛RL"] = mc_strategy

    # 对决
    results = {}
    print("\n" + "=" * 60)
    print("⚔️  开始模拟对决！")
    print("=" * 60)

    for name, strategy in strategies.items():
        print(f"\n▶ 运行 [{name}]...")
        game = BlackjackGame()
        sim = Simulator(game)
        stats = sim.run(
            strategy,
            num_rounds=NUM_ROUNDS,
            initial_balance=INITIAL_BALANCE,
            progress_interval=NUM_ROUNDS // 5,
        )
        results[name] = stats
        print(stats.summary())

    # 汇总对比
    print("\n" + "=" * 60)
    print("📊 策略对比排行榜")
    print("=" * 60)
    print(f"{'策略':<16} {'胜率':>8} {'ROI':>10} {'总盈亏':>14} {'庄家优势':>10}")
    print("-" * 60)

    sorted_results = sorted(results.items(), key=lambda x: x[1].roi, reverse=True)
    for rank, (name, stats) in enumerate(sorted_results, 1):
        medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else "  "
        print(
            f"{medal}{name:<14} "
            f"{stats.win_rate:>7.1f}% "
            f"{stats.roi:>+9.2f}% "
            f"${stats.total_payoff:>+12,.0f} "
            f"{stats.house_edge:>+9.2f}%"
        )
    print("=" * 60)


if __name__ == "__main__":
    main()
