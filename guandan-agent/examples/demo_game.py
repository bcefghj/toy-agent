#!/usr/bin/env python3
"""
掼蛋AI实战演示
4个AI Agent自动对战，展示完整的决策过程
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guandan.game import GuandanGame
from guandan.agent import AgentAnalyzer


def demo_single_hand():
    """演示单局对战"""
    print("=" * 70)
    print("  🃏 掼蛋AI Agent - 单局演示")
    print("=" * 70)

    game = GuandanGame(verbose=True)
    game.setup_agents(difficulty="expert")
    result = game.play_hand()

    print("\n📊 对局统计:")
    print(f"  获胜队伍: 队伍{result['winning_team']}")
    print(f"  结果类型: {result['result_type']}")
    print(f"  总回合数: {result['tricks_played']}")


def demo_full_match():
    """演示完整比赛"""
    print("=" * 70)
    print("  🃏 掼蛋AI Agent - 完整比赛演示")
    print("  目标: 先到A级获胜")
    print("=" * 70)

    game = GuandanGame(verbose=True)
    match_result = game.play_match(max_hands=30)

    print("\n" + "=" * 70)
    print("  📊 比赛总结")
    print("=" * 70)
    if match_result["winner"] >= 0:
        print(f"  🏆 获胜: 队伍{match_result['winner']}")
    else:
        print("  ⏰ 比赛超时未分胜负")
    print(f"  总局数: {match_result['total_hands']}")
    print(f"  最终级别: 队伍0={match_result['final_levels'][0]}, "
          f"队伍1={match_result['final_levels'][1]}")

    wins = {0: 0, 1: 0}
    for r in match_result["results"]:
        if "winning_team" in r:
            wins[r["winning_team"]] += 1
    print(f"  各局胜场: 队伍0={wins[0]}局, 队伍1={wins[1]}局")


def demo_hand_analysis():
    """演示手牌分析"""
    from guandan.deck import Deck
    from guandan.card import Rank

    print("=" * 70)
    print("  🃏 掼蛋AI Agent - 手牌分析演示")
    print("=" * 70)

    deck = Deck(Rank.TWO)
    hands = deck.deal(4)

    for i, hand in enumerate(hands):
        hand.sort(key=lambda c: (c.game_rank(Rank.TWO), c.suit))
        print(f"\n--- 玩家{i} 手牌 ---")
        print("  " + " ".join(repr(c) for c in hand))
        analysis = AgentAnalyzer.analyze_hand(hand, Rank.TWO)
        print(f"  总张数: {analysis['total_cards']}")
        print(f"  炸弹数: {analysis['bombs']}")
        if analysis['bomb_details']:
            for b in analysis['bomb_details']:
                print(f"    → {b}")
        print(f"  顺子数: {analysis['straights']}")
        print(f"  对子数: {analysis['pairs']}")
        print(f"  大牌数: {analysis['high_cards']}")
        print(f"  百搭牌: {analysis['wilds']}")
        print(f"  王牌数: {analysis['jokers']}")
        print(f"  综合实力: {analysis['strength']}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="掼蛋AI Agent 演示")
    parser.add_argument("mode", nargs="?", default="single",
                        choices=["single", "match", "analysis"],
                        help="演示模式: single(单局), match(完整比赛), analysis(手牌分析)")
    args = parser.parse_args()

    if args.mode == "single":
        demo_single_hand()
    elif args.mode == "match":
        demo_full_match()
    elif args.mode == "analysis":
        demo_hand_analysis()
