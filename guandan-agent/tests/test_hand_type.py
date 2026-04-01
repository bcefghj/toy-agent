"""牌型识别测试"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guandan.card import Card, Suit, Rank
from guandan.hand_type import (
    identify_hand, HandCategory, find_all_hands, find_valid_plays
)


def make_cards(specs):
    """便捷建牌: [(rank, suit), ...]"""
    return [Card(r, s) for r, s in specs]


def test_single():
    cards = make_cards([(Rank.ACE, Suit.SPADE)])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.SINGLE


def test_pair():
    cards = make_cards([(Rank.KING, Suit.SPADE), (Rank.KING, Suit.HEART)])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.PAIR


def test_triple():
    cards = make_cards([
        (Rank.SEVEN, Suit.SPADE), (Rank.SEVEN, Suit.HEART),
        (Rank.SEVEN, Suit.CLUB),
    ])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.TRIPLE


def test_bomb_4():
    cards = make_cards([
        (Rank.NINE, Suit.SPADE), (Rank.NINE, Suit.HEART),
        (Rank.NINE, Suit.CLUB), (Rank.NINE, Suit.DIAMOND),
    ])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.BOMB
    assert h.bomb_size == 4


def test_bomb_5():
    cards = make_cards([
        (Rank.SIX, Suit.SPADE), (Rank.SIX, Suit.HEART),
        (Rank.SIX, Suit.CLUB), (Rank.SIX, Suit.DIAMOND),
        (Rank.SIX, Suit.SPADE),
    ])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.BOMB
    assert h.bomb_size == 5


def test_joker_bomb():
    cards = [
        Card(Rank.BLACK_JOKER, Suit.JOKER), Card(Rank.BLACK_JOKER, Suit.JOKER),
        Card(Rank.RED_JOKER, Suit.JOKER), Card(Rank.RED_JOKER, Suit.JOKER),
    ]
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.JOKER_BOMB


def test_straight():
    cards = make_cards([
        (Rank.FIVE, Suit.SPADE), (Rank.SIX, Suit.HEART),
        (Rank.SEVEN, Suit.CLUB), (Rank.EIGHT, Suit.DIAMOND),
        (Rank.NINE, Suit.SPADE),
    ])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.STRAIGHT


def test_full_house():
    cards = make_cards([
        (Rank.JACK, Suit.SPADE), (Rank.JACK, Suit.HEART),
        (Rank.JACK, Suit.CLUB), (Rank.QUEEN, Suit.DIAMOND),
        (Rank.QUEEN, Suit.SPADE),
    ])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.FULL_HOUSE


def test_tube():
    cards = make_cards([
        (Rank.THREE, Suit.SPADE), (Rank.THREE, Suit.HEART),
        (Rank.FOUR, Suit.CLUB), (Rank.FOUR, Suit.DIAMOND),
        (Rank.FIVE, Suit.SPADE), (Rank.FIVE, Suit.HEART),
    ])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.TUBE


def test_plate():
    cards = make_cards([
        (Rank.EIGHT, Suit.SPADE), (Rank.EIGHT, Suit.HEART),
        (Rank.EIGHT, Suit.CLUB), (Rank.NINE, Suit.DIAMOND),
        (Rank.NINE, Suit.SPADE), (Rank.NINE, Suit.HEART),
    ])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.PLATE


def test_straight_flush():
    cards = make_cards([
        (Rank.TEN, Suit.HEART), (Rank.JACK, Suit.HEART),
        (Rank.QUEEN, Suit.HEART), (Rank.KING, Suit.HEART),
        (Rank.ACE, Suit.HEART),
    ])
    h = identify_hand(cards, Rank.TWO)
    assert h.category == HandCategory.STRAIGHT_FLUSH


def test_beats():
    pair_low = identify_hand(
        make_cards([(Rank.THREE, Suit.SPADE), (Rank.THREE, Suit.HEART)]),
        Rank.TWO
    )
    pair_high = identify_hand(
        make_cards([(Rank.KING, Suit.SPADE), (Rank.KING, Suit.HEART)]),
        Rank.TWO
    )
    assert pair_high.beats(pair_low)
    assert not pair_low.beats(pair_high)


def test_bomb_beats_normal():
    pair = identify_hand(
        make_cards([(Rank.ACE, Suit.SPADE), (Rank.ACE, Suit.HEART)]),
        Rank.TWO
    )
    bomb = identify_hand(
        make_cards([
            (Rank.THREE, Suit.SPADE), (Rank.THREE, Suit.HEART),
            (Rank.THREE, Suit.CLUB), (Rank.THREE, Suit.DIAMOND),
        ]),
        Rank.TWO
    )
    assert bomb.beats(pair)
    assert not pair.beats(bomb)


def test_find_valid_plays():
    hand = make_cards([
        (Rank.THREE, Suit.SPADE), (Rank.FIVE, Suit.HEART),
        (Rank.KING, Suit.CLUB), (Rank.ACE, Suit.DIAMOND),
    ])
    last = identify_hand(
        make_cards([(Rank.TEN, Suit.SPADE)]),
        Rank.TWO
    )
    valid = find_valid_plays(hand, last, Rank.TWO)
    assert all(h.beats(last) for h in valid)


if __name__ == "__main__":
    test_single()
    test_pair()
    test_triple()
    test_bomb_4()
    test_bomb_5()
    test_joker_bomb()
    test_straight()
    test_full_house()
    test_tube()
    test_plate()
    test_straight_flush()
    test_beats()
    test_bomb_beats_normal()
    test_find_valid_plays()
    print("✅ 所有牌型测试通过!")
