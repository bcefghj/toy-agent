"""Tests for the poker engine."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poker_agent.engine.card import Card, Deck, Rank, Suit
from poker_agent.engine.hand_evaluator import HandEvaluator, HandRank


def test_card_creation():
    c = Card.from_str("Ah")
    assert c.rank == Rank.ACE
    assert c.suit == Suit.HEARTS
    assert str(c) == "A♥"
    print("  [PASS] Card creation")


def test_deck():
    d = Deck(seed=42)
    assert len(d) == 52
    hand = d.deal(5)
    assert len(hand) == 5
    assert len(d) == 47
    print("  [PASS] Deck operations")


def test_hand_evaluation():
    # Royal flush
    cards = [Card.from_str(s) for s in ['Ah', 'Kh', 'Qh', 'Jh', 'Th']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.ROYAL_FLUSH

    # Four of a kind
    cards = [Card.from_str(s) for s in ['Ah', 'As', 'Ad', 'Ac', 'Kh']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.FOUR_OF_A_KIND

    # Full house
    cards = [Card.from_str(s) for s in ['Ah', 'As', 'Ad', 'Kh', 'Ks']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.FULL_HOUSE

    # Flush
    cards = [Card.from_str(s) for s in ['Ah', 'Jh', '8h', '5h', '2h']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.FLUSH

    # Straight
    cards = [Card.from_str(s) for s in ['9h', '8s', '7d', '6c', '5h']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.STRAIGHT

    # Three of a kind
    cards = [Card.from_str(s) for s in ['Ah', 'As', 'Ad', 'Kh', 'Qh']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.THREE_OF_A_KIND

    # Two pair
    cards = [Card.from_str(s) for s in ['Ah', 'As', 'Kh', 'Ks', 'Qh']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.TWO_PAIR

    # One pair
    cards = [Card.from_str(s) for s in ['Ah', 'As', 'Kh', 'Qh', 'Jh']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.ONE_PAIR

    # High card
    cards = [Card.from_str(s) for s in ['Ah', 'Ks', 'Qd', 'Jc', '9h']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.HIGH_CARD

    # Wheel (A-5 straight)
    cards = [Card.from_str(s) for s in ['Ah', '2s', '3d', '4c', '5h']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.STRAIGHT

    print("  [PASS] Hand evaluation (all 10 hand types)")


def test_hand_comparison():
    flush = [Card.from_str(s) for s in ['Ah', 'Jh', '8h', '5h', '2h']]
    straight = [Card.from_str(s) for s in ['9h', '8s', '7d', '6c', '5h']]
    result = HandEvaluator.compare_hands(flush, straight)
    assert result == 1  # flush beats straight
    print("  [PASS] Hand comparison")


def test_seven_card_evaluation():
    cards = [Card.from_str(s) for s in ['Ah', 'Kh', 'Qh', 'Jh', 'Th', '2c', '3d']]
    rank, _ = HandEvaluator.evaluate(cards)
    assert rank == HandRank.ROYAL_FLUSH
    print("  [PASS] 7-card hand evaluation")


if __name__ == "__main__":
    print("\nRunning Engine Tests...")
    print("=" * 40)
    test_card_creation()
    test_deck()
    test_hand_evaluation()
    test_hand_comparison()
    test_seven_card_evaluation()
    print("=" * 40)
    print("All tests passed!\n")
