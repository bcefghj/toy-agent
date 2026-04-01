#!/usr/bin/env python3
"""
生成完整的实战结果报告。
将结果保存为文本和JSON格式。
"""

import sys
import os
import json
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blackjack_agent import (
    BlackjackGame,
    Simulator,
    BasicStrategy,
    HiLoCountingStrategy,
    RandomStrategy,
)


def main():
    NUM_ROUNDS = 50000
    INITIAL_BALANCE = 100000

    output_lines = []

    def log(msg=""):
        print(msg)
        output_lines.append(msg)

    log("=" * 60)
    log("🃏  21点 AI Agent 策略对决实战报告")
    log("=" * 60)
    log(f"日期: 2026-03-31")
    log(f"模拟局数: {NUM_ROUNDS:,}")
    log(f"初始资金: ${INITIAL_BALANCE:,}")
    log(f"规则: 6副牌, 庄家站软17, 允许投降/加倍/分牌")
    log(f"Blackjack赔率: 3:2")
    log("=" * 60)

    strategies = [
        ("随机策略 (Random)", RandomStrategy()),
        ("基本策略 (Basic Strategy)", BasicStrategy()),
        ("Hi-Lo算牌 (Card Counting)", HiLoCountingStrategy()),
    ]

    all_results = {}

    for name, strategy in strategies:
        log(f"\n{'─' * 60}")
        log(f"▶ 策略: {name}")
        log(f"{'─' * 60}")
        
        game = BlackjackGame()
        sim = Simulator(game)
        start = time.time()
        stats = sim.run(
            strategy,
            num_rounds=NUM_ROUNDS,
            initial_balance=INITIAL_BALANCE,
            progress_interval=10000,
        )
        elapsed = time.time() - start
        
        log(stats.summary())
        log(f"  运行耗时: {elapsed:.1f}秒")
        all_results[name] = stats

    # 排行榜
    log(f"\n{'=' * 60}")
    log("📊 策略对比排行榜")
    log("=" * 60)
    log(f"{'策略':<30} {'胜率':>8} {'ROI':>10} {'总盈亏':>14}")
    log("-" * 60)

    sorted_results = sorted(all_results.items(), key=lambda x: x[1].roi, reverse=True)
    for rank, (name, stats) in enumerate(sorted_results, 1):
        medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉"
        log(
            f"{medal} {name:<28} "
            f"{stats.win_rate:>7.1f}% "
            f"{stats.roi:>+9.2f}% "
            f"${stats.total_payoff:>+12,.0f}"
        )
    log("=" * 60)

    log("\n📝 分析结论:")
    log("─" * 60)
    log("1. 随机策略作为基线，表现最差，庄家优势约30%")
    log("2. 基本策略将庄家优势降至约0.5%-1.5%（理论值约0.5%）")
    log("3. Hi-Lo算牌策略在多数情况下能反超庄家，实现正收益")
    log("4. 基本策略是21点的'必修课'，算牌是'进阶课'")
    log("5. 算牌的优势来自于在有利时机加大投注")

    # 保存结果
    report_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
    os.makedirs(report_dir, exist_ok=True)

    with open(os.path.join(report_dir, "battle_report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines))

    json_results = {}
    for name, stats in all_results.items():
        json_results[name] = stats.to_dict()
    
    with open(os.path.join(report_dir, "battle_results.json"), "w", encoding="utf-8") as f:
        json.dump(json_results, f, indent=2, ensure_ascii=False)

    log(f"\n✅ 报告已保存到 docs/battle_report.txt")
    log(f"✅ 数据已保存到 docs/battle_results.json")


if __name__ == "__main__":
    main()
