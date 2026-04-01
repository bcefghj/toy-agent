"""
核心功能测试
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mahjong_agent.tiles import Tile, TileSuit, TileSet
from mahjong_agent.hand import Hand, Meld
from mahjong_agent.player import Player
from mahjong_agent.game import MahjongGame
from mahjong_agent.agent import MahjongAgent
from mahjong_agent.scorer import MahjongScorer


def test_tile_creation():
    """测试牌创建"""
    t = Tile(TileSuit.WAN, 1)
    assert str(t) == "1万"
    assert t.is_number_tile
    assert t.is_terminal
    assert not t.is_honor_tile

    t2 = Tile(TileSuit.FENG, 1)
    assert str(t2) == "东风"
    assert t2.is_honor_tile
    assert not t2.is_number_tile

    t3 = Tile(TileSuit.JIAN, 1)
    assert str(t3) == "中"
    print("✅ 牌创建测试通过")


def test_tile_set():
    """测试牌组"""
    tiles = TileSet.create_full_set()
    assert len(tiles) == 144
    print("✅ 牌组测试通过 (共144张)")


def test_winning_detection():
    """测试胡牌检测"""
    winning_hand = Hand([
        Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 2), Tile(TileSuit.WAN, 3),
        Tile(TileSuit.BING, 4), Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 6),
        Tile(TileSuit.TIAO, 7), Tile(TileSuit.TIAO, 8), Tile(TileSuit.TIAO, 9),
        Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1),
        Tile(TileSuit.JIAN, 2), Tile(TileSuit.JIAN, 2),
    ])
    assert winning_hand.is_winning(), "标准胡牌应该检测为胡"

    non_winning = Hand([
        Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 2), Tile(TileSuit.WAN, 4),
        Tile(TileSuit.BING, 4), Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 6),
        Tile(TileSuit.TIAO, 7), Tile(TileSuit.TIAO, 8), Tile(TileSuit.TIAO, 9),
        Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1),
        Tile(TileSuit.JIAN, 2), Tile(TileSuit.JIAN, 2),
    ])
    assert not non_winning.is_winning(), "非胡牌应该检测为否"

    print("✅ 胡牌检测测试通过")


def test_shanten():
    """测试向听数"""
    tenpai = Hand([
        Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 2), Tile(TileSuit.WAN, 3),
        Tile(TileSuit.BING, 4), Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 6),
        Tile(TileSuit.TIAO, 7), Tile(TileSuit.TIAO, 8), Tile(TileSuit.TIAO, 9),
        Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1),
        Tile(TileSuit.JIAN, 2),
    ])
    shanten = tenpai.calculate_shanten()
    assert shanten == 0, f"听牌应该向听数为0, 实际为{shanten}"

    waiting = tenpai.get_waiting_tiles()
    assert len(waiting) > 0, "听牌应该有等待的牌"
    assert Tile(TileSuit.JIAN, 2) in waiting, "应该听发"

    print(f"✅ 向听数测试通过 (听牌: {TileSet.tiles_to_str(waiting)})")


def test_scorer():
    """测试番种计算"""
    scorer = MahjongScorer()

    hand = Hand([
        Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 1),
        Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 5),
        Tile(TileSuit.TIAO, 9), Tile(TileSuit.TIAO, 9), Tile(TileSuit.TIAO, 9),
        Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1),
        Tile(TileSuit.JIAN, 3), Tile(TileSuit.JIAN, 3),
    ])
    fan, fan_list = scorer.calculate_fan(hand)
    print(f"  碰碰和牌型: {fan}番 {[str(f) for f in fan_list]}")
    assert fan > 0, "碰碰和应该有番"

    print("✅ 番种计算测试通过")


def test_agent():
    """测试AI Agent"""
    player = Player("测试Agent", 0)
    player.hand = Hand([
        Tile(TileSuit.WAN, 1), Tile(TileSuit.WAN, 2), Tile(TileSuit.WAN, 3),
        Tile(TileSuit.BING, 4), Tile(TileSuit.BING, 5), Tile(TileSuit.BING, 6),
        Tile(TileSuit.TIAO, 7), Tile(TileSuit.TIAO, 8), Tile(TileSuit.TIAO, 9),
        Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1), Tile(TileSuit.FENG, 1),
        Tile(TileSuit.JIAN, 2),
    ])

    agent = MahjongAgent(player)

    player.hand.add_tile(Tile(TileSuit.WAN, 5))
    game_state = {"progress": 0.3, "opponents": []}
    discard, reason = agent.decide_discard(game_state)
    print(f"  Agent决策: {reason}")
    assert discard is not None

    report = agent.get_analysis_report()
    assert "向听" in report

    print("✅ Agent决策测试通过")


def test_game():
    """测试完整对局"""
    game = MahjongGame(seed=42)
    game.setup_all_agents()
    game.verbose = False
    result = game.play()

    assert result["turns"] > 0
    assert "scores" in result
    print(f"  对局结果: 轮次{result['turns']}, "
          f"{'赢家:'+result.get('winner_name','') if result.get('winner') is not None else '流局'}")
    print(f"  分数: {result['scores']}")

    print("✅ 完整对局测试通过")


def run_all_tests():
    print("\n" + "="*60)
    print("  🧪 麻将Agent 单元测试")
    print("="*60 + "\n")

    tests = [
        test_tile_creation,
        test_tile_set,
        test_winning_detection,
        test_shanten,
        test_scorer,
        test_agent,
        test_game,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"❌ {test.__name__} 失败: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print(f"\n{'='*60}")
    print(f"  测试结果: {passed}通过, {failed}失败, 共{passed+failed}个")
    print(f"{'='*60}")

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
