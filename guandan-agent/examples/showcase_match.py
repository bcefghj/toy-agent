#!/usr/bin/env python3
"""
掼蛋AI Agent 实战展示
生成完整的比赛记录，用于GitHub展示
"""
import sys
import os
import json
import random
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guandan.game import GuandanGame
from guandan.agent import AgentAnalyzer


def run_showcase():
    """运行展示对局并保存结果"""
    random.seed(42)

    print("╔" + "═" * 68 + "╗")
    print("║" + "  🃏 掼蛋 (Guandan) AI Agent - 实战展示".center(60) + "║")
    print("║" + f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".center(60) + "║")
    print("╚" + "═" * 68 + "╝")
    print()

    game = GuandanGame(verbose=True)

    print("🎮 比赛设置:")
    print("  · 4个Expert级AI对战")
    print("  · 队伍0: 南(AI-S) & 北(AI-N)")
    print("  · 队伍1: 西(AI-W) & 东(AI-E)")
    print("  · 目标: 先升到A级获胜")
    print()

    match_result = game.play_match(max_hands=25)

    print("\n" + "╔" + "═" * 68 + "╗")
    print("║" + "  📊 比赛统计报告".center(62) + "║")
    print("╚" + "═" * 68 + "╝")

    if match_result["winner"] >= 0:
        print(f"\n  🏆 获胜队伍: 队伍{match_result['winner']}")
    else:
        print(f"\n  ⏰ 比赛超时")
    print(f"  📋 总局数: {match_result['total_hands']}")
    print(f"  📈 最终级别: 队伍0 = "
          f"{GuandanGame.LEVEL_ORDER[min(match_result['final_levels'][0], 12)].display()}, "
          f"队伍1 = "
          f"{GuandanGame.LEVEL_ORDER[min(match_result['final_levels'][1], 12)].display()}")

    wins = {0: 0, 1: 0}
    result_types = {}
    total_tricks = 0
    for r in match_result["results"]:
        if "winning_team" in r:
            wins[r["winning_team"]] += 1
        rt = r.get("result_type", "未知")
        result_types[rt] = result_types.get(rt, 0) + 1
        total_tricks += r.get("tricks_played", 0)

    print(f"\n  📊 胜场统计:")
    print(f"    队伍0: {wins[0]}局胜")
    print(f"    队伍1: {wins[1]}局胜")
    print(f"\n  📊 结果类型分布:")
    for rt, count in sorted(result_types.items()):
        print(f"    {rt}: {count}次")
    print(f"\n  📊 平均每局回合数: {total_tricks / max(len(match_result['results']), 1):.1f}")

    report = {
        "date": datetime.now().isoformat(),
        "winner": match_result["winner"],
        "total_hands": match_result["total_hands"],
        "final_levels": match_result["final_levels"],
        "wins": wins,
        "result_types": result_types,
        "avg_tricks": total_tricks / max(len(match_result["results"]), 1),
    }

    report_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "docs", "match_report.json"
    )
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"\n  💾 详细报告已保存至: {report_path}")

    return match_result


if __name__ == "__main__":
    run_showcase()
