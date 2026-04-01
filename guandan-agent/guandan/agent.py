"""
掼蛋AI决策Agent

策略体系:
1. 牌力评估 - 评估手牌整体实力
2. 出牌策略 - 根据场上情况选择最优出牌
3. 队友配合 - 与队友协同作战
4. 炸弹管理 - 合理使用炸弹资源
5. 记牌器   - 追踪已出的牌
"""
import random
from typing import List, Optional, Dict, Tuple
from collections import Counter
from guandan.card import Card, Rank, Suit
from guandan.hand_type import (
    HandType, HandCategory, find_all_hands, find_valid_plays, identify_hand
)


class CardTracker:
    """记牌器 - 追踪已打出的牌"""

    def __init__(self, level_rank: Rank):
        self.level_rank = level_rank
        self.played_cards: List[Card] = []
        self.played_count: Counter = Counter()

    def record(self, cards: List[Card]):
        for c in cards:
            self.played_cards.append(c)
            self.played_count[c.game_rank(self.level_rank)] += 1

    def remaining_count(self, game_rank: int) -> int:
        """某个点数还剩几张未出 (两副牌每个点数最多8张)"""
        if game_rank >= 16:
            total = 2
        else:
            total = 8
        return total - self.played_count.get(game_rank, 0)

    def total_bombs_possible(self) -> int:
        """估算场上还可能存在的炸弹数"""
        bomb_count = 0
        for gr in range(2, 18):
            rem = self.remaining_count(gr)
            if rem >= 4:
                bomb_count += 1
        return bomb_count


class GuandanAgent:
    """掼蛋AI智能体"""

    DIFFICULTY_WEIGHTS = {
        "easy": {"aggression": 0.3, "bomb_threshold": 0.8, "cooperation": 0.3},
        "medium": {"aggression": 0.5, "bomb_threshold": 0.5, "cooperation": 0.6},
        "hard": {"aggression": 0.7, "bomb_threshold": 0.3, "cooperation": 0.85},
        "expert": {"aggression": 0.85, "bomb_threshold": 0.15, "cooperation": 0.95},
    }

    def __init__(self, player_id: int, team: int, level_rank: Rank = Rank.TWO,
                 difficulty: str = "expert"):
        self.player_id = player_id
        self.team = team
        self.level_rank = level_rank
        self.difficulty = difficulty
        self.weights = self.DIFFICULTY_WEIGHTS.get(difficulty,
                                                    self.DIFFICULTY_WEIGHTS["expert"])
        self.tracker = CardTracker(level_rank)
        self.hand: List[Card] = []
        self.partner_hand_size: int = 27
        self.opponent_hand_sizes: List[int] = [27, 27]
        self.pass_count: int = 0
        self.last_played_by: int = -1

    def set_hand(self, cards: List[Card]):
        self.hand = sorted(cards, key=lambda c: (c.game_rank(self.level_rank), c.suit))

    def update_game_state(self, played_by: int, cards: List[Card],
                          partner_hand_size: int,
                          opponent_hand_sizes: List[int]):
        """更新游戏状态"""
        if cards:
            self.tracker.record(cards)
        self.partner_hand_size = partner_hand_size
        self.opponent_hand_sizes = opponent_hand_sizes
        self.last_played_by = played_by

    def evaluate_hand_strength(self) -> float:
        """评估手牌整体实力 (0-1)"""
        if not self.hand:
            return 1.0
        score = 0.0
        all_plays = find_all_hands(self.hand, self.level_rank)

        bombs = [h for h in all_plays if h.is_bomb]
        score += len(bombs) * 15

        high_cards = [c for c in self.hand if c.game_rank(self.level_rank) >= 13]
        score += len(high_cards) * 3

        wilds = [c for c in self.hand if c.is_wild]
        score += len(wilds) * 8

        jokers = [c for c in self.hand if c.is_joker()]
        score += len(jokers) * 5

        rank_groups = Counter(c.game_rank(self.level_rank) for c in self.hand)
        for count in rank_groups.values():
            if count >= 3:
                score += count * 2

        max_score = 100.0
        return min(score / max_score, 1.0)

    def decide(self, last_hand: Optional[HandType],
               last_player_id: int,
               is_free_play: bool = False) -> Optional[HandType]:
        """
        核心决策函数
        last_hand: 上一手牌 (None表示自由出牌)
        last_player_id: 上一手出牌的玩家ID
        is_free_play: 是否为自由出牌(首发或上一轮无人跟)
        """
        if is_free_play or last_hand is None or last_hand.category == HandCategory.PASS:
            return self._free_play()
        return self._follow_play(last_hand, last_player_id)

    def _free_play(self) -> Optional[HandType]:
        """自由出牌策略"""
        all_plays = find_all_hands(self.hand, self.level_rank)
        if not all_plays:
            return None

        non_bombs = [h for h in all_plays if not h.is_bomb]
        if not non_bombs:
            return all_plays[0]

        if len(self.hand) <= 5:
            return self._endgame_strategy(all_plays)

        if self._should_help_partner():
            return self._cooperative_play(non_bombs)

        singles = [h for h in non_bombs if h.category == HandCategory.SINGLE]
        pairs = [h for h in non_bombs if h.category == HandCategory.PAIR]
        triples = [h for h in non_bombs if h.category == HandCategory.TRIPLE]
        combos = [h for h in non_bombs if h.category in (
            HandCategory.STRAIGHT, HandCategory.TUBE, HandCategory.PLATE,
            HandCategory.FULL_HOUSE)]

        if combos:
            combos.sort(key=lambda h: h.key_rank)
            return combos[0]

        hand_strength = self.evaluate_hand_strength()
        if hand_strength > 0.6 and pairs:
            pairs.sort(key=lambda h: h.key_rank, reverse=True)
            return pairs[0]

        if singles:
            singles.sort(key=lambda h: h.key_rank)
            return singles[0]

        if pairs:
            pairs.sort(key=lambda h: h.key_rank)
            return pairs[0]

        if triples:
            triples.sort(key=lambda h: h.key_rank)
            return triples[0]

        return non_bombs[0]

    def _follow_play(self, last_hand: HandType,
                     last_player_id: int) -> Optional[HandType]:
        """跟牌策略"""
        valid_plays = find_valid_plays(self.hand, last_hand, self.level_rank)
        if not valid_plays:
            return None

        is_partner = self._is_partner(last_player_id)

        if is_partner:
            return self._follow_partner(valid_plays, last_hand)

        return self._follow_opponent(valid_plays, last_hand)

    def _follow_partner(self, valid_plays: List[HandType],
                        last_hand: HandType) -> Optional[HandType]:
        """队友出牌，配合策略"""
        non_bombs = [h for h in valid_plays if not h.is_bomb]
        if not non_bombs:
            return None

        if self.partner_hand_size <= 3:
            return None

        non_bombs.sort(key=lambda h: h.key_rank)
        return non_bombs[0]

    def _follow_opponent(self, valid_plays: List[HandType],
                         last_hand: HandType) -> Optional[HandType]:
        """对手出牌，压制策略"""
        non_bombs = [h for h in valid_plays if not h.is_bomb]
        bombs = [h for h in valid_plays if h.is_bomb]

        opp_min_hand = min(self.opponent_hand_sizes) if self.opponent_hand_sizes else 27

        if non_bombs:
            non_bombs.sort(key=lambda h: h.key_rank)
            if opp_min_hand <= 3 and bombs:
                return self._select_smallest_bomb(bombs)
            return non_bombs[0]

        if bombs and self._should_use_bomb(opp_min_hand):
            return self._select_smallest_bomb(bombs)

        return None

    def _should_use_bomb(self, opp_min_hand: int) -> bool:
        """是否应该使用炸弹"""
        if opp_min_hand <= 2:
            return True
        if len(self.hand) <= 5:
            return True
        threshold = self.weights["bomb_threshold"]
        hand_str = self.evaluate_hand_strength()
        if hand_str > 0.7:
            return True
        return random.random() > threshold

    def _select_smallest_bomb(self, bombs: List[HandType]) -> HandType:
        """选择最小的炸弹"""
        bombs.sort(key=lambda h: (h.category.value, h.bomb_size, h.key_rank))
        return bombs[0]

    def _should_help_partner(self) -> bool:
        """判断是否应该帮助队友"""
        if self.partner_hand_size <= 5:
            return random.random() < self.weights["cooperation"]
        return False

    def _cooperative_play(self, non_bombs: List[HandType]) -> HandType:
        """配合队友出牌"""
        singles = [h for h in non_bombs if h.category == HandCategory.SINGLE]
        if singles:
            singles.sort(key=lambda h: h.key_rank, reverse=True)
            return singles[0]
        non_bombs.sort(key=lambda h: h.key_rank, reverse=True)
        return non_bombs[0]

    def _endgame_strategy(self, all_plays: List[HandType]) -> Optional[HandType]:
        """残局策略 - 手牌较少时的决策"""
        hand_type = identify_hand(self.hand, self.level_rank)
        if hand_type is not None:
            return hand_type

        bombs = [h for h in all_plays if h.is_bomb]
        if bombs:
            non_bombs = [h for h in all_plays if not h.is_bomb]
            if non_bombs:
                non_bombs.sort(key=lambda h: (-len(h.cards), h.key_rank))
                return non_bombs[0]
            return bombs[0]

        all_plays.sort(key=lambda h: (-len(h.cards), h.key_rank))
        return all_plays[0] if all_plays else None

    def _is_partner(self, player_id: int) -> bool:
        return (player_id % 2) == (self.player_id % 2)

    def remove_played_cards(self, hand_type: HandType):
        """从手牌中移除已出的牌"""
        for card in hand_type.cards:
            for i, hc in enumerate(self.hand):
                if hc.rank == card.rank and hc.suit == card.suit:
                    self.hand.pop(i)
                    break


class AgentAnalyzer:
    """Agent分析器 - 提供牌局分析和解说"""

    @staticmethod
    def analyze_hand(cards: List[Card], level_rank: Rank) -> dict:
        """分析手牌组成"""
        rank_groups = Counter(c.game_rank(level_rank) for c in cards)
        all_plays = find_all_hands(cards, level_rank)

        bombs = [h for h in all_plays if h.is_bomb]
        straights = [h for h in all_plays if h.category == HandCategory.STRAIGHT]
        pairs = [h for h in all_plays if h.category == HandCategory.PAIR]

        analysis = {
            "total_cards": len(cards),
            "bombs": len(bombs),
            "bomb_details": [repr(b) for b in bombs],
            "straights": len(straights),
            "pairs": len(pairs),
            "high_cards": len([c for c in cards if c.game_rank(level_rank) >= 13]),
            "wilds": len([c for c in cards if c.is_wild]),
            "jokers": len([c for c in cards if c.is_joker()]),
            "strength": "强" if len(bombs) >= 2 else ("中" if len(bombs) >= 1 else "弱"),
        }
        return analysis

    @staticmethod
    def explain_decision(hand_type: HandType, context: str = "") -> str:
        """解释AI的出牌决策"""
        if hand_type is None:
            return "选择不出(PASS) - 保留实力等待更好时机"

        explanations = {
            HandCategory.SINGLE: "出单张",
            HandCategory.PAIR: "出对子",
            HandCategory.TRIPLE: "出三条",
            HandCategory.FULL_HOUSE: "出三带二",
            HandCategory.STRAIGHT: "出顺子",
            HandCategory.TUBE: "出连对(木板)",
            HandCategory.PLATE: "出钢板(连三条)",
            HandCategory.BOMB: f"出{hand_type.bomb_size}张炸弹!",
            HandCategory.STRAIGHT_FLUSH: "出同花顺!",
            HandCategory.JOKER_BOMB: "出天王炸弹!!!",
        }
        base = explanations.get(hand_type.category, "未知牌型")
        card_str = " ".join(repr(c) for c in hand_type.cards)
        return f"{base}: {card_str} {context}"
