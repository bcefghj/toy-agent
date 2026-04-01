#!/usr/bin/env python3
"""核心单元测试。"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blackjack_agent.card import Card, Deck, Shoe
from blackjack_agent.hand import Hand
from blackjack_agent.game import BlackjackGame
from blackjack_agent.strategies import BasicStrategy, HiLoCountingStrategy, Action


def test_card():
    c = Card("A", "♠")
    assert c.value == 11
    assert c.is_ace
    assert c.hilo_value == -1
    assert str(c) == "A♠"

    c2 = Card("5", "♥")
    assert c2.value == 5
    assert c2.hilo_value == 1
    print("✅ Card 测试通过")


def test_deck():
    d = Deck()
    assert len(d) == 52
    d.shuffle()
    assert len(d) == 52
    print("✅ Deck 测试通过")


def test_shoe():
    s = Shoe(num_decks=6)
    assert len(s) == 312
    card = s.deal()
    assert len(s) == 311
    assert isinstance(card, Card)
    print("✅ Shoe 测试通过")


def test_hand():
    h = Hand()
    h.add_card(Card("A", "♠"))
    h.add_card(Card("K", "♥"))
    assert h.value == 21
    assert h.is_blackjack
    assert not h.is_busted
    assert h.is_soft

    h2 = Hand()
    h2.add_card(Card("10", "♠"))
    h2.add_card(Card("6", "♥"))
    assert h2.value == 16
    assert not h2.is_blackjack
    assert not h2.is_soft

    h3 = Hand()
    h3.add_card(Card("A", "♠"))
    h3.add_card(Card("A", "♥"))
    assert h3.value == 12
    assert h3.is_pair

    # 爆牌测试
    h4 = Hand()
    h4.add_card(Card("10", "♠"))
    h4.add_card(Card("6", "♥"))
    h4.add_card(Card("8", "♦"))
    assert h4.is_busted
    assert h4.value == 24

    # A的软硬切换
    h5 = Hand()
    h5.add_card(Card("A", "♠"))
    h5.add_card(Card("6", "♥"))
    assert h5.value == 17
    assert h5.is_soft
    h5.add_card(Card("8", "♦"))
    assert h5.value == 15
    assert not h5.is_soft

    print("✅ Hand 测试通过")


def test_basic_strategy():
    bs = BasicStrategy()

    # 硬手17停牌
    h = Hand()
    h.add_card(Card("10", "♠"))
    h.add_card(Card("7", "♥"))
    assert bs.decide(h, Card("6", "♠")) == Action.STAND

    # 11加倍
    h2 = Hand()
    h2.add_card(Card("5", "♠"))
    h2.add_card(Card("6", "♥"))
    assert bs.decide(h2, Card("6", "♠")) == Action.DOUBLE

    # 8要牌
    h3 = Hand()
    h3.add_card(Card("5", "♠"))
    h3.add_card(Card("3", "♥"))
    assert bs.decide(h3, Card("10", "♠")) == Action.HIT

    # A,A分牌
    h4 = Hand()
    h4.add_card(Card("A", "♠"))
    h4.add_card(Card("A", "♥"))
    assert bs.decide(h4, Card("6", "♠")) == Action.SPLIT

    # 8,8分牌
    h5 = Hand()
    h5.add_card(Card("8", "♠"))
    h5.add_card(Card("8", "♥"))
    assert bs.decide(h5, Card("10", "♠")) == Action.SPLIT

    print("✅ BasicStrategy 测试通过")


def test_hilo():
    hl = HiLoCountingStrategy()
    assert hl.running_count == 0

    hl.notify_card(Card("2", "♠"))  # +1
    hl.notify_card(Card("5", "♥"))  # +1
    hl.notify_card(Card("K", "♦"))  # -1
    assert hl.running_count == 1

    hl.notify_reshuffle()
    assert hl.running_count == 0

    print("✅ HiLo 测试通过")


def test_game():
    game = BlackjackGame()
    strategy = BasicStrategy()
    result = game.play_round(strategy)
    assert result is not None
    assert len(result.player_hands) > 0
    assert result.dealer_hand is not None
    print("✅ Game 测试通过")


if __name__ == "__main__":
    test_card()
    test_deck()
    test_shoe()
    test_hand()
    test_basic_strategy()
    test_hilo()
    test_game()
    print("\n🎉 所有测试通过！")
