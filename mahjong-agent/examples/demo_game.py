#!/usr/bin/env python3
"""
麻将Agent 实战演示
完整的4人AI对局 + 详细分析报告
"""

import sys
import os
import time
import random
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mahjong_agent.tiles import Tile, TileSuit, TileSet
from mahjong_agent.hand import Hand
from mahjong_agent.player import Player
from mahjong_agent.game import MahjongGame
from mahjong_agent.agent import MahjongAgent
from mahjong_agent.scorer import MahjongScorer


def demo_hand_analysis():
    """演示手牌分析功能"""
    print("\n" + "="*60)
    print("  🀄 演示1: 手牌分析")
    print("="*60)

    hand = Hand([
        Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 2), Tile(TileSuit.WAN, 3),
        Tile(TileSuit.BING, 4), Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 6),
        Tile(TileSuit.TIAO, 7), Tile(TileSuit.TIAO, 8), Tile(TileSuit.TIAO, 9),
        Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1),
        Tile(TileSuit.JIAN, 1),
    ])

    print(f"\n手牌: {hand.display()}")
    shanten = hand.calculate_shanten()
    print(f"向听数: {shanten}")

    if shanten == 0:
        waiting = hand.get_waiting_tiles()
        print(f"听牌: {TileSet.tiles_to_str(waiting)}")

    print("\n打牌建议:")
    candidates = hand.get_discard_candidates()
    for tile, s, useful in candidates[:5]:
        print(f"  打 {tile}: 向听{s}, 进张{len(useful)}种")
        if useful:
            print(f"    进张牌: {TileSet.tiles_to_str(useful[:8])}")


def demo_winning_detection():
    """演示胡牌检测"""
    print("\n" + "="*60)
    print("  🀄 演示2: 胡牌检测与番种计算")
    print("="*60)

    test_cases = [
        {
            "name": "平和型",
            "tiles": [
                Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 2), Tile(TileSuit.WAN, 3),
                Tile(TileSuit.WAN, 4), Tile(TileSuit.WAN, 5), Tile(TileSuit.WAN, 6),
                Tile(TileSuit.BING, 2), Tile(TileSuit.BING, 3), Tile(TileSuit.BING, 4),
                Tile(TileSuit.TIAO, 5), Tile(TileSuit.TIAO, 6), Tile(TileSuit.TIAO, 7),
                Tile(TileSuit.JIAN, 2), Tile(TileSuit.JIAN, 2),
            ]
        },
        {
            "name": "碰碰和型",
            "tiles": [
                Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 1),
                Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 5),
                Tile(TileSuit.TIAO, 9), Tile(TileSuit.TIAO, 9), Tile(TileSuit.TIAO, 9),
                Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1),
                Tile(TileSuit.JIAN, 3), Tile(TileSuit.JIAN, 3),
            ]
        },
        {
            "name": "清一色型",
            "tiles": [
                Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 2), Tile(TileSuit.WAN, 3),
                Tile(TileSuit.WAN, 3), Tile(TileSuit.WAN, 4), Tile(TileSuit.WAN, 5),
                Tile(TileSuit.WAN, 5), Tile(TileSuit.WAN, 6), Tile(TileSuit.WAN, 7),
                Tile(TileSuit.WAN, 7), Tile(TileSuit.WAN, 8), Tile(TileSuit.WAN, 9),
                Tile(TileSuit.WAN, 9), Tile(TileSuit.WAN, 9),
            ]
        },
        {
            "name": "混一色风牌型",
            "tiles": [
                Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 2), Tile(TileSuit.WAN, 3),
                Tile(TileSuit.WAN, 7), Tile(TileSuit.WAN, 8), Tile(TileSuit.WAN, 9),
                Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1),
                Tile(TileSuit.FENG, 2), Tile(TileSuit.FENG, 2), Tile(TileSuit.FENG, 2),
                Tile(TileSuit.JIAN, 1), Tile(TileSuit.JIAN, 1),
            ]
        },
    ]

    scorer = MahjongScorer()
    for tc in test_cases:
        hand = Hand(tc["tiles"])
        print(f"\n--- {tc['name']} ---")
        print(f"手牌: {hand.display()}")
        print(f"胡牌: {'✅ 是' if hand.is_winning() else '❌ 否'}")
        if hand.is_winning():
            fan, fan_list = scorer.calculate_fan(hand)
            print(f"番数: {fan}番")
            for f in fan_list:
                print(f"  • {f.name}: {f.fan}番 {f.description}")


def demo_full_game():
    """演示完整对局"""
    print("\n" + "="*60)
    print("  🀄 演示3: 完整AI对局")
    print("="*60)

    seed = int(time.time()) % 10000
    print(f"\n随机种子: {seed}")

    game = MahjongGame(
        player_names=["🤖东家Agent", "🤖南家Agent", "🤖西家Agent", "🤖北家Agent"],
        seed=seed
    )
    game.setup_all_agents()
    game.verbose = True

    result = game.play()

    print(game.get_game_summary())

    return result


def demo_shanten_progression():
    """演示向听数变化过程"""
    print("\n" + "="*60)
    print("  🀄 演示4: 向听数变化追踪")
    print("="*60)

    random.seed(42)

    hand = Hand([
        Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 3), Tile(TileSuit.WAN, 5),
        Tile(TileSuit.BING, 2), Tile(TileSuit.BING, 4), Tile(TileSuit.BING, 8),
        Tile(TileSuit.TIAO, 1), Tile(TileSuit.TIAO, 6), Tile(TileSuit.TIAO, 9),
        Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 3), Tile(TileSuit.JIAN, 1),
        Tile(TileSuit.JIAN, 3),
    ])

    print(f"\n初始手牌: {TileSet.tiles_to_str(hand.tiles)}")
    print(f"初始向听: {hand.calculate_shanten()}")

    available_tiles = TileSet.create_full_set()
    random.shuffle(available_tiles)
    available_tiles = [t for t in available_tiles if t.suit != TileSuit.HUA]

    player = Player("模拟玩家", 0)
    player.hand = hand
    agent = MahjongAgent(player)

    for turn in range(20):
        if not available_tiles:
            break

        draw_tile = available_tiles.pop()
        hand.add_tile(draw_tile)

        if hand.is_winning():
            print(f"\n🎉 第{turn+1}巡 摸{draw_tile} -> 胡牌！")
            print(f"  最终手牌: {TileSet.tiles_to_str(hand.tiles)}")
            scorer = MahjongScorer()
            fan, fan_list = scorer.calculate_fan(hand)
            print(f"  番数: {fan}番 {[str(f) for f in fan_list]}")
            break

        game_state = {"progress": turn / 30, "opponents": []}
        discard, reason = agent.decide_discard(game_state)
        old_shanten = hand.calculate_shanten()
        hand.remove_tile(discard)
        new_shanten = hand.calculate_shanten()

        arrow = "↑" if new_shanten < old_shanten else ("→" if new_shanten == old_shanten else "↓")
        print(f"  第{turn+1:2d}巡: 摸{draw_tile} 打{discard} "
              f"向听:{old_shanten}{arrow}{new_shanten} | {reason}")

        if new_shanten == 0:
            waiting = hand.get_waiting_tiles()
            if waiting:
                print(f"         🎯 听牌！听: {TileSet.tiles_to_str(waiting)}")

    print(f"\n最终手牌: {TileSet.tiles_to_str(hand.tiles)}")
    print(f"最终向听: {hand.calculate_shanten()}")


def demo_multi_games():
    """多局对战统计"""
    print("\n" + "="*60)
    print("  🀄 演示5: 多局对战统计 (10局)")
    print("="*60)

    stats = {i: {"wins": 0, "score": 0} for i in range(4)}
    draws = 0
    names = ["东家Agent", "南家Agent", "西家Agent", "北家Agent"]

    for game_num in range(10):
        game = MahjongGame(player_names=names, seed=game_num * 137 + 42)
        game.setup_all_agents()
        game.verbose = False
        result = game.play()

        if result["is_draw"]:
            draws += 1
            status = "流局"
        else:
            winner = result["winner"]
            stats[winner]["wins"] += 1
            status = f"{names[winner]}胜"

        for i, name in enumerate(names):
            stats[i]["score"] += result["scores"][name]

        scores = result["scores"]
        score_str = " ".join(f"{names[i]}:{scores[names[i]]:+4d}" for i in range(4))
        print(f"  第{game_num+1:2d}局: {status} | 轮次:{result['turns']:3d} | 分数: {score_str}")

    print(f"\n📊 统计结果 (共10局, 流局{draws}局):")
    print(f"{'='*60}")
    for i in range(4):
        win_rate = stats[i]["wins"] / 10 * 100
        avg_score = stats[i]["score"] / 10
        bar = "█" * int(win_rate / 5)
        print(f"  {names[i]}: 胜{stats[i]['wins']:2d}局 ({win_rate:5.1f}%) "
              f"平均分:{avg_score:+7.1f} {bar}")


def main():
    print("\n" + "🀄"*30)
    print("   麻将Agent - 智能国标麻将AI系统 v1.0")
    print("   基于向听数分析+牌效率+蒙特卡洛模拟")
    print("🀄"*30)
    print(f"\n运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    demo_hand_analysis()
    demo_winning_detection()
    demo_shanten_progression()
    demo_full_game()
    demo_multi_games()

    print("\n\n" + "="*60)
    print("  ✅ 所有演示完成！")
    print("="*60)


if __name__ == "__main__":
    main()
