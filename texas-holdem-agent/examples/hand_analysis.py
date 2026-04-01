#!/usr/bin/env python3
"""
=============================================================================
Hand Analysis Demo - Analyze specific poker hands
手牌分析演示 - 分析特定的扑克牌局
=============================================================================
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poker_agent.engine.card import Card
from poker_agent.engine.hand_evaluator import HandEvaluator, HandRank, HAND_RANK_NAMES
from poker_agent.agents.monte_carlo_agent import MonteCarloAgent


def analyze_hand(hole_cards_str: list, community_str: list = None, num_opponents: int = 1):
    """Analyze a poker hand and calculate equity."""
    hole_cards = [Card.from_str(s) for s in hole_cards_str]
    community = [Card.from_str(s) for s in community_str] if community_str else []

    print(f"\n{'─'*50}")
    print(f"  手牌: {' '.join(str(c) for c in hole_cards)}")
    if community:
        print(f"  公共牌: {' '.join(str(c) for c in community)}")
    print(f"  对手数: {num_opponents}")
    print(f"{'─'*50}")

    if len(hole_cards + community) >= 5:
        hand_rank, kickers = HandEvaluator.evaluate(hole_cards + community)
        print(f"  当前牌型: {HandEvaluator.hand_name(hand_rank)}")
    else:
        print(f"  当前牌型: (需要至少5张牌)")

    mc = MonteCarloAgent(num_simulations=5000)
    equity = mc.calculate_equity(hole_cards, community, num_opponents)
    print(f"  胜率 (Equity): {equity:.1%}")
    print(f"  期望值评级: ", end="")

    if equity > 0.75:
        print("★★★★★ 极强手牌，可以激进加注")
    elif equity > 0.60:
        print("★★★★☆ 强手牌，适合加注或跟注")
    elif equity > 0.45:
        print("★★★☆☆ 中等手牌，可以跟注")
    elif equity > 0.30:
        print("★★☆☆☆ 弱手牌，谨慎行事")
    else:
        print("★☆☆☆☆ 极弱，考虑弃牌")

    return equity


def demo_classic_hands():
    """Demonstrate analysis of classic poker scenarios."""
    print("\n" + "=" * 60)
    print("  经典手牌分析 - Classic Hand Analysis")
    print("=" * 60)

    print("\n\n▶ 场景1: Pocket Aces (口袋A) - 翻牌前")
    analyze_hand(['Ah', 'As'], num_opponents=1)

    print("\n\n▶ 场景2: Pocket Aces vs Flop with Flush Draw")
    analyze_hand(['Ah', 'As'], ['Kh', '9h', '3h'], num_opponents=1)

    print("\n\n▶ 场景3: AK Suited (大同花AK) - 翻牌前")
    analyze_hand(['Ah', 'Kh'], num_opponents=1)

    print("\n\n▶ 场景4: AK hits Top Pair on Flop")
    analyze_hand(['Ah', 'Kh'], ['Ks', '7d', '2c'], num_opponents=1)

    print("\n\n▶ 场景5: Flush Draw on the Flop")
    analyze_hand(['Jh', '9h'], ['Ah', '5h', '3c'], num_opponents=1)

    print("\n\n▶ 场景6: Open-Ended Straight Draw")
    analyze_hand(['9c', '8c'], ['7d', '6h', '2s'], num_opponents=1)

    print("\n\n▶ 场景7: Set on the Flop (暗三条)")
    analyze_hand(['7h', '7d'], ['7s', 'Kc', '3d'], num_opponents=1)

    print("\n\n▶ 场景8: Pocket Pair vs Multiple Opponents")
    analyze_hand(['Tc', 'Td'], num_opponents=5)

    print("\n\n▶ 场景9: Full Board - Made Straight")
    analyze_hand(['Jh', 'Td'], ['9c', '8s', '7d', '2h', '3c'], num_opponents=1)

    print("\n\n▶ 场景10: Weak Hand - 7-2 offsuit (最差起手牌)")
    analyze_hand(['7h', '2c'], num_opponents=1)


def demo_equity_vs_opponents():
    """Show how equity changes with number of opponents."""
    print("\n\n" + "=" * 60)
    print("  胜率 vs 对手数量 - Equity vs Number of Opponents")
    print("=" * 60)

    hands = [
        (['Ah', 'As'], "AA (Pocket Aces)"),
        (['Ah', 'Kh'], "AKs (Ace-King Suited)"),
        (['Jc', 'Td'], "JTo (Jack-Ten Offsuit)"),
        (['5h', '5c'], "55 (Pocket Fives)"),
    ]

    for cards, name in hands:
        print(f"\n  {name}:")
        mc = MonteCarloAgent(num_simulations=3000)
        hole = [Card.from_str(s) for s in cards]
        for n_opp in [1, 2, 3, 5, 8]:
            eq = mc.calculate_equity(hole, [], n_opp)
            bar = "█" * int(eq * 40)
            print(f"    vs {n_opp} opponents: {eq:5.1%} {bar}")


if __name__ == "__main__":
    print("\n" + "🃏" * 30)
    print("  TEXAS HOLD'EM HAND ANALYZER")
    print("  德州扑克手牌分析器")
    print("🃏" * 30)

    demo_classic_hands()
    demo_equity_vs_opponents()

    print("\n\n" + "=" * 60)
    print("  分析完成! Analysis Complete!")
    print("=" * 60)
