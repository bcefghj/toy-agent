"""牌面和牌组测试"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guandan.card import Card, Suit, Rank
from guandan.deck import Deck


def test_card_creation():
    c = Card(Rank.ACE, Suit.SPADE)
    assert c.rank == Rank.ACE
    assert c.suit == Suit.SPADE
    assert repr(c) == "A♠"


def test_card_comparison():
    c1 = Card(Rank.THREE, Suit.HEART)
    c2 = Card(Rank.KING, Suit.SPADE)
    assert c1 < c2


def test_joker():
    bj = Card(Rank.BLACK_JOKER, Suit.JOKER)
    rj = Card(Rank.RED_JOKER, Suit.JOKER)
    assert bj.is_joker()
    assert rj.is_joker()
    assert bj < rj


def test_game_rank():
    level = Rank.FIVE
    c_five = Card(Rank.FIVE, Suit.SPADE)
    c_ace = Card(Rank.ACE, Suit.SPADE)
    assert c_five.game_rank(level) == 15
    assert c_ace.game_rank(level) == 14


def test_wild_card():
    c = Card(Rank.TWO, Suit.HEART, is_wild=True)
    assert c.is_wild
    c.set_wild_as(Rank.ACE, Suit.SPADE)
    assert c.effective_rank == Rank.ACE
    assert c.effective_suit == Suit.SPADE


def test_deck_size():
    deck = Deck(Rank.TWO)
    assert len(deck.cards) == 108


def test_deck_deal():
    deck = Deck(Rank.TWO)
    hands = deck.deal(4)
    assert len(hands) == 4
    assert all(len(h) == 27 for h in hands)


def test_deck_wild_cards():
    deck = Deck(Rank.FIVE)
    wilds = [c for c in deck.cards if c.is_wild]
    assert len(wilds) == 2
    for w in wilds:
        assert w.rank == Rank.FIVE
        assert w.suit == Suit.HEART


if __name__ == "__main__":
    test_card_creation()
    test_card_comparison()
    test_joker()
    test_game_rank()
    test_wild_card()
    test_deck_size()
    test_deck_deal()
    test_deck_wild_cards()
    print("✅ 所有牌面测试通过!")
