#!/usr/bin/env python3
"""
掼蛋AI详细复盘演示
逐步展示AI的思考过程和决策依据
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guandan.card import Card, Rank, Suit
from guandan.deck import Deck
from guandan.player import Player
from guandan.agent import GuandanAgent, AgentAnalyzer
from guandan.hand_type import HandType, HandCategory, find_all_hands, find_valid_plays


def detailed_replay():
    """详细复盘：展示一局游戏的每一步决策"""
    print("=" * 70)
    print("  🎯 掼蛋AI Agent - 详细复盘")
    print("  展示AI每步决策的思考过程")
    print("=" * 70)

    level_rank = Rank.TWO
    deck = Deck(level_rank)
    hands = deck.deal(4)

    players = []
    agents = []
    names = ["南(AI-S)", "西(AI-W)", "北(AI-N)", "东(AI-E)"]
    for i in range(4):
        p = Player(i, names[i], i % 2)
        p.receive_cards(hands[i])
        players.append(p)

        a = GuandanAgent(i, i % 2, level_rank, "expert")
        a.set_hand(list(hands[i]))
        agents.append(a)

    print("\n📋 初始手牌:")
    for i, p in enumerate(players):
        analysis = AgentAnalyzer.analyze_hand(p.hand, level_rank)
        print(f"\n  {p.name} (队伍{p.team}):")
        print(f"    手牌: {p.hand_display(level_rank)}")
        print(f"    分析: 炸弹{analysis['bombs']}个, "
              f"大牌{analysis['high_cards']}张, "
              f"实力{analysis['strength']}")

    print(f"\n{'─'*70}")
    print("  开始出牌 (展示前30个回合)")
    print(f"{'─'*70}")

    current = 0
    last_hand = None
    last_player = 0
    passes = 0
    move_count = 0
    max_moves = 30

    while move_count < max_moves:
        p = players[current]
        a = agents[current]

        if p.is_finished:
            current = (current + 1) % 4
            passes += 1
            if passes >= 3:
                last_hand = None
                passes = 0
            continue

        is_free = (last_hand is None or passes >= 3 or last_player == current)
        if is_free:
            last_hand = None
            passes = 0

        a.update_game_state(
            current, [],
            partner_hand_size=players[(current + 2) % 4].hand_size,
            opponent_hand_sizes=[
                players[(current + 1) % 4].hand_size,
                players[(current + 3) % 4].hand_size,
            ]
        )

        move_count += 1
        strength = a.evaluate_hand_strength()
        print(f"\n  ── 第{move_count}手 ── {p.name} (队伍{p.team})")
        print(f"    手牌实力: {strength:.2f}")
        print(f"    剩余牌数: {p.hand_size}")

        if is_free:
            print(f"    状态: 自由出牌")
            all_plays = find_all_hands(a.hand, level_rank)
            print(f"    可选方案: {len(all_plays)}种")
        else:
            print(f"    状态: 需要跟牌 (上家: {repr(last_hand)})")
            valid = find_valid_plays(a.hand, last_hand, level_rank)
            print(f"    可压方案: {len(valid)}种")

        decision = a.decide(last_hand, last_player, is_free)

        if decision is None:
            passes += 1
            print(f"    决策: PASS (不出)")
            if passes >= 3:
                last_hand = None
                passes = 0
        else:
            passes = 0
            explanation = AgentAnalyzer.explain_decision(decision)
            print(f"    决策: {explanation}")

            p.play_cards(decision.cards)
            a.remove_played_cards(decision)
            for ag in agents:
                ag.tracker.record(decision.cards)

            last_hand = decision
            last_player = current

            if p.is_finished:
                print(f"    ★ {p.name} 出完所有牌!")

        current = (current + 1) % 4

    print(f"\n{'─'*70}")
    print("  复盘结束 (已展示前30手)")
    print(f"{'─'*70}")

    print("\n📊 当前状态:")
    for p in players:
        status = "✅ 已出完" if p.is_finished else f"剩余{p.hand_size}张"
        print(f"  {p.name}: {status}")


if __name__ == "__main__":
    detailed_replay()
