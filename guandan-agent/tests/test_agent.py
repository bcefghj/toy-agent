"""AI Agent决策测试"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guandan.card import Card, Suit, Rank
from guandan.agent import GuandanAgent, AgentAnalyzer
from guandan.hand_type import identify_hand, HandCategory


def make_cards(specs):
    return [Card(r, s) for r, s in specs]


def test_agent_free_play():
    """测试自由出牌"""
    agent = GuandanAgent(0, 0, Rank.TWO, "expert")
    hand = make_cards([
        (Rank.THREE, Suit.SPADE), (Rank.FIVE, Suit.HEART),
        (Rank.SEVEN, Suit.CLUB), (Rank.NINE, Suit.DIAMOND),
        (Rank.JACK, Suit.SPADE), (Rank.KING, Suit.HEART),
    ])
    agent.set_hand(hand)
    decision = agent.decide(None, -1, is_free_play=True)
    assert decision is not None


def test_agent_follow_play():
    """测试跟牌"""
    agent = GuandanAgent(0, 0, Rank.TWO, "expert")
    hand = make_cards([
        (Rank.THREE, Suit.SPADE), (Rank.FIVE, Suit.HEART),
        (Rank.KING, Suit.CLUB), (Rank.ACE, Suit.DIAMOND),
    ])
    agent.set_hand(hand)
    last = identify_hand(
        make_cards([(Rank.TEN, Suit.SPADE)]),
        Rank.TWO
    )
    decision = agent.decide(last, 1, is_free_play=False)
    assert decision is not None
    assert decision.beats(last)


def test_agent_pass():
    """测试无法出牌时PASS"""
    agent = GuandanAgent(0, 0, Rank.TWO, "expert")
    hand = make_cards([
        (Rank.THREE, Suit.SPADE), (Rank.FOUR, Suit.HEART),
    ])
    agent.set_hand(hand)
    last = identify_hand(
        make_cards([(Rank.ACE, Suit.SPADE)]),
        Rank.TWO
    )
    decision = agent.decide(last, 1, is_free_play=False)
    if decision is not None:
        assert decision.beats(last)


def test_hand_analysis():
    """测试手牌分析"""
    hand = make_cards([
        (Rank.THREE, Suit.SPADE), (Rank.THREE, Suit.HEART),
        (Rank.THREE, Suit.CLUB), (Rank.THREE, Suit.DIAMOND),
        (Rank.FIVE, Suit.HEART), (Rank.SIX, Suit.CLUB),
        (Rank.KING, Suit.SPADE), (Rank.ACE, Suit.HEART),
    ])
    analysis = AgentAnalyzer.analyze_hand(hand, Rank.TWO)
    assert analysis["bombs"] >= 1
    assert analysis["total_cards"] == 8


def test_agent_remove_cards():
    """测试移除出过的牌"""
    agent = GuandanAgent(0, 0, Rank.TWO, "expert")
    hand = make_cards([
        (Rank.THREE, Suit.SPADE), (Rank.FIVE, Suit.HEART),
        (Rank.KING, Suit.CLUB),
    ])
    agent.set_hand(hand)
    decision = agent.decide(None, -1, is_free_play=True)
    if decision:
        before = len(agent.hand)
        agent.remove_played_cards(decision)
        assert len(agent.hand) < before


def test_hand_strength():
    """测试手牌实力评估"""
    agent = GuandanAgent(0, 0, Rank.TWO, "expert")
    weak_hand = make_cards([
        (Rank.THREE, Suit.SPADE), (Rank.FOUR, Suit.HEART),
        (Rank.SIX, Suit.CLUB),
    ])
    strong_hand = make_cards([
        (Rank.ACE, Suit.SPADE), (Rank.ACE, Suit.HEART),
        (Rank.ACE, Suit.CLUB), (Rank.ACE, Suit.DIAMOND),
        (Rank.KING, Suit.SPADE), (Rank.KING, Suit.HEART),
    ])
    agent.set_hand(weak_hand)
    weak_str = agent.evaluate_hand_strength()
    agent.set_hand(strong_hand)
    strong_str = agent.evaluate_hand_strength()
    assert strong_str > weak_str


if __name__ == "__main__":
    test_agent_free_play()
    test_agent_follow_play()
    test_agent_pass()
    test_hand_analysis()
    test_agent_remove_cards()
    test_hand_strength()
    print("✅ 所有Agent测试通过!")
