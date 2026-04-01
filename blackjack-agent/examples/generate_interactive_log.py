#!/usr/bin/env python3
"""生成详细交互式对局记录，保存到docs。"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blackjack_agent import BlackjackGame, HiLoCountingStrategy


def main():
    strategy = HiLoCountingStrategy()
    game = BlackjackGame()
    game.add_observer(strategy)

    balance = 10000
    num_rounds = 30
    lines = []

    def log(msg=""):
        print(msg)
        lines.append(msg)

    log("=" * 55)
    log("🃏  21点 AI Agent 实战详细记录")
    log("=" * 55)
    log(f"策略: Hi-Lo 算牌策略")
    log(f"初始资金: $10,000")
    log(f"规则: 6副牌, 庄家站软17")
    log("=" * 55)

    # 临时重定向print来捕获verbose输出
    import io
    from contextlib import redirect_stdout

    for i in range(1, num_rounds + 1):
        log(f"\n{'─' * 55}")
        log(f"第 {i} 局 | 余额: ${balance:,.0f} | "
            f"RC: {strategy.running_count:+d} | "
            f"TC: {strategy.true_count:+.1f}")
        log(f"{'─' * 55}")

        f = io.StringIO()
        with redirect_stdout(f):
            result = game.play_round(strategy, verbose=True)
        
        verbose_output = f.getvalue()
        for line in verbose_output.strip().split("\n"):
            log(line)

        balance += result.total_payoff

    log(f"\n{'═' * 55}")
    log(f"最终余额: ${balance:,.0f}")
    log(f"盈亏: ${balance - 10000:+,.0f}")
    log(f"{'═' * 55}")

    report_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
    os.makedirs(report_dir, exist_ok=True)
    with open(os.path.join(report_dir, "interactive_log.txt"), "w", encoding="utf-8") as f_out:
        f_out.write("\n".join(lines))
    log(f"\n✅ 记录已保存到 docs/interactive_log.txt")


if __name__ == "__main__":
    main()
