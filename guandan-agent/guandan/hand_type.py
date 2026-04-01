"""
掼蛋牌型识别与比较模块

牌型说明:
- 单张 (SINGLE)
- 对子 (PAIR)
- 三条 (TRIPLE)
- 三带二/飞机 (FULL_HOUSE): 三条+对子
- 顺子 (STRAIGHT): 5张连续牌
- 连对/木板 (TUBE): 3个连续对子
- 钢板 (PLATE): 2个连续三条
- 炸弹 (BOMB): 4张及以上同点数
- 同花顺 (STRAIGHT_FLUSH): 5张同花色连续牌
- 天王炸 (JOKER_BOMB): 4张大小王
"""
from enum import IntEnum
from typing import List, Optional, Tuple
from collections import Counter
from guandan.card import Card, Rank, Suit


class HandCategory(IntEnum):
    PASS = 0
    SINGLE = 1
    PAIR = 2
    TRIPLE = 3
    FULL_HOUSE = 4
    STRAIGHT = 5
    TUBE = 6         # 连对 (3连对)
    PLATE = 7        # 钢板 (2连三条)
    BOMB = 10        # 炸弹 (4张+)
    STRAIGHT_FLUSH = 11
    JOKER_BOMB = 12


class HandType:
    """牌型封装"""

    def __init__(self, category: HandCategory, cards: List[Card],
                 key_rank: int = 0, bomb_size: int = 0,
                 level_rank: Optional[Rank] = None):
        self.category = category
        self.cards = cards
        self.key_rank = key_rank
        self.bomb_size = bomb_size
        self.level_rank = level_rank

    @property
    def is_bomb(self) -> bool:
        return self.category in (
            HandCategory.BOMB, HandCategory.STRAIGHT_FLUSH,
            HandCategory.JOKER_BOMB,
        )

    def beats(self, other: "HandType") -> bool:
        """判断当前牌型能否打过对方牌型"""
        if other.category == HandCategory.PASS:
            return True

        if self.category == HandCategory.JOKER_BOMB:
            return other.category != HandCategory.JOKER_BOMB

        if other.category == HandCategory.JOKER_BOMB:
            return False

        if self.is_bomb and not other.is_bomb:
            return True
        if not self.is_bomb and other.is_bomb:
            return False

        if self.is_bomb and other.is_bomb:
            return self._compare_bombs(other)

        if self.category != other.category:
            return False
        if len(self.cards) != len(other.cards):
            return False
        return self.key_rank > other.key_rank

    def _compare_bombs(self, other: "HandType") -> bool:
        """炸弹比较: 同花顺 > 普通炸弹; 同类比张数再比点数"""
        if self.category == HandCategory.STRAIGHT_FLUSH:
            if other.category == HandCategory.STRAIGHT_FLUSH:
                return self.key_rank > other.key_rank
            if other.category == HandCategory.BOMB:
                return other.bomb_size < 6
        if self.category == HandCategory.BOMB:
            if other.category == HandCategory.STRAIGHT_FLUSH:
                return self.bomb_size >= 6
            if self.bomb_size != other.bomb_size:
                return self.bomb_size > other.bomb_size
            return self.key_rank > other.key_rank
        return False

    def __repr__(self):
        card_str = " ".join(repr(c) for c in self.cards)
        return f"[{self.category.name}] {card_str}"


def _game_ranks(cards: List[Card], level_rank: Rank) -> List[int]:
    return [c.game_rank(level_rank) for c in cards]


def identify_hand(cards: List[Card], level_rank: Rank = Rank.TWO) -> Optional[HandType]:
    """识别牌型，返回HandType或None(无效牌型)"""
    n = len(cards)
    if n == 0:
        return HandType(HandCategory.PASS, [], level_rank=level_rank)

    ranks = _game_ranks(cards, level_rank)
    rank_counts = Counter(ranks)

    if n == 1:
        return HandType(HandCategory.SINGLE, cards, key_rank=ranks[0],
                        level_rank=level_rank)

    if n == 2:
        if rank_counts.most_common(1)[0][1] == 2:
            return HandType(HandCategory.PAIR, cards, key_rank=ranks[0],
                            level_rank=level_rank)

    if n == 3:
        if rank_counts.most_common(1)[0][1] == 3:
            return HandType(HandCategory.TRIPLE, cards, key_rank=ranks[0],
                            level_rank=level_rank)

    joker_count = sum(1 for c in cards if c.is_joker())
    if n == 4 and joker_count == 4:
        return HandType(HandCategory.JOKER_BOMB, cards, key_rank=200,
                        level_rank=level_rank)

    if n >= 4 and len(rank_counts) == 1:
        r = ranks[0]
        return HandType(HandCategory.BOMB, cards, key_rank=r,
                        bomb_size=n, level_rank=level_rank)

    if n == 5:
        fh = _check_full_house(cards, ranks, rank_counts, level_rank)
        if fh:
            return fh

        sf = _check_straight_flush(cards, ranks, level_rank)
        if sf:
            return sf

        st = _check_straight(cards, ranks, level_rank)
        if st:
            return st

    if n == 6:
        tube = _check_tube(cards, ranks, rank_counts, level_rank)
        if tube:
            return tube

        plate = _check_plate(cards, ranks, rank_counts, level_rank)
        if plate:
            return plate

    return None


def _check_full_house(cards, ranks, rank_counts, level_rank) -> Optional[HandType]:
    """检查三带二"""
    if len(rank_counts) == 2:
        counts = rank_counts.most_common()
        if counts[0][1] == 3 and counts[1][1] == 2:
            return HandType(HandCategory.FULL_HOUSE, cards,
                            key_rank=counts[0][0], level_rank=level_rank)
    return None


def _check_straight(cards, ranks, level_rank) -> Optional[HandType]:
    """检查顺子 (5张连续)"""
    sorted_ranks = sorted(ranks)
    if sorted_ranks[-1] - sorted_ranks[0] == 4 and len(set(sorted_ranks)) == 5:
        if all(r <= 14 for r in sorted_ranks):
            return HandType(HandCategory.STRAIGHT, cards,
                            key_rank=max(sorted_ranks), level_rank=level_rank)
    return None


def _check_straight_flush(cards, ranks, level_rank) -> Optional[HandType]:
    """检查同花顺"""
    suits = set(c.effective_suit for c in cards)
    if len(suits) == 1 and suits.pop() != Suit.JOKER:
        sorted_ranks = sorted(ranks)
        if sorted_ranks[-1] - sorted_ranks[0] == 4 and len(set(sorted_ranks)) == 5:
            if all(r <= 14 for r in sorted_ranks):
                return HandType(HandCategory.STRAIGHT_FLUSH, cards,
                                key_rank=max(sorted_ranks), level_rank=level_rank)
    return None


def _check_tube(cards, ranks, rank_counts, level_rank) -> Optional[HandType]:
    """检查连对/木板 (3个连续对子)"""
    if len(rank_counts) == 3 and all(v == 2 for v in rank_counts.values()):
        sorted_r = sorted(rank_counts.keys())
        if sorted_r[-1] - sorted_r[0] == 2:
            return HandType(HandCategory.TUBE, cards,
                            key_rank=max(sorted_r), level_rank=level_rank)
    return None


def _check_plate(cards, ranks, rank_counts, level_rank) -> Optional[HandType]:
    """检查钢板 (2个连续三条)"""
    if len(rank_counts) == 2 and all(v == 3 for v in rank_counts.values()):
        sorted_r = sorted(rank_counts.keys())
        if sorted_r[1] - sorted_r[0] == 1:
            return HandType(HandCategory.PLATE, cards,
                            key_rank=max(sorted_r), level_rank=level_rank)
    return None


def find_all_hands(cards: List[Card], level_rank: Rank = Rank.TWO) -> List[HandType]:
    """从手牌中找出所有可能的出牌组合"""
    results = []
    ranks_map: dict = {}
    for c in cards:
        gr = c.game_rank(level_rank)
        ranks_map.setdefault(gr, []).append(c)

    for gr, group in ranks_map.items():
        if len(group) >= 1:
            results.append(HandType(HandCategory.SINGLE, [group[0]],
                                    key_rank=gr, level_rank=level_rank))
        if len(group) >= 2:
            results.append(HandType(HandCategory.PAIR, group[:2],
                                    key_rank=gr, level_rank=level_rank))
        if len(group) >= 3:
            results.append(HandType(HandCategory.TRIPLE, group[:3],
                                    key_rank=gr, level_rank=level_rank))
        if len(group) >= 4:
            for size in range(4, len(group) + 1):
                results.append(HandType(HandCategory.BOMB, group[:size],
                                        key_rank=gr, bomb_size=size,
                                        level_rank=level_rank))

    sorted_grs = sorted(ranks_map.keys())

    for i in range(len(sorted_grs) - 4):
        seq = sorted_grs[i:i+5]
        if seq[-1] - seq[0] == 4 and all(r <= 14 for r in seq):
            combo = [ranks_map[r][0] for r in seq]
            results.append(HandType(HandCategory.STRAIGHT, combo,
                                    key_rank=seq[-1], level_rank=level_rank))

            suits_groups = {}
            for r in seq:
                for c in ranks_map[r]:
                    suits_groups.setdefault(c.effective_suit, []).append(c)
            for s, s_cards in suits_groups.items():
                if s != Suit.JOKER and len(s_cards) >= 5:
                    sf_ranks = sorted(set(c.game_rank(level_rank) for c in s_cards))
                    for j in range(len(sf_ranks) - 4):
                        sf_seq = sf_ranks[j:j+5]
                        if sf_seq[-1] - sf_seq[0] == 4:
                            sf_combo = []
                            used_ranks_set = set()
                            for c in s_cards:
                                cr = c.game_rank(level_rank)
                                if cr in sf_seq and cr not in used_ranks_set:
                                    sf_combo.append(c)
                                    used_ranks_set.add(cr)
                            if len(sf_combo) == 5:
                                results.append(HandType(
                                    HandCategory.STRAIGHT_FLUSH, sf_combo,
                                    key_rank=sf_seq[-1], level_rank=level_rank))

    for i in range(len(sorted_grs) - 2):
        seq3 = sorted_grs[i:i+3]
        if seq3[-1] - seq3[0] == 2:
            if all(len(ranks_map[r]) >= 2 for r in seq3):
                combo = []
                for r in seq3:
                    combo.extend(ranks_map[r][:2])
                results.append(HandType(HandCategory.TUBE, combo,
                                        key_rank=seq3[-1], level_rank=level_rank))

    for i in range(len(sorted_grs) - 1):
        seq2 = sorted_grs[i:i+2]
        if seq2[1] - seq2[0] == 1:
            if all(len(ranks_map[r]) >= 3 for r in seq2):
                combo = []
                for r in seq2:
                    combo.extend(ranks_map[r][:3])
                results.append(HandType(HandCategory.PLATE, combo,
                                        key_rank=seq2[-1], level_rank=level_rank))

    for gr_triple, group_t in ranks_map.items():
        if len(group_t) >= 3:
            for gr_pair, group_p in ranks_map.items():
                if gr_pair != gr_triple and len(group_p) >= 2:
                    combo = group_t[:3] + group_p[:2]
                    results.append(HandType(HandCategory.FULL_HOUSE, combo,
                                            key_rank=gr_triple,
                                            level_rank=level_rank))

    jokers = [c for c in cards if c.is_joker()]
    if len(jokers) == 4:
        results.append(HandType(HandCategory.JOKER_BOMB, jokers,
                                key_rank=200, level_rank=level_rank))

    return results


def find_valid_plays(cards: List[Card], last_hand: Optional[HandType],
                     level_rank: Rank = Rank.TWO) -> List[HandType]:
    """找出所有能打过上家的合法出牌"""
    all_hands = find_all_hands(cards, level_rank)
    if last_hand is None or last_hand.category == HandCategory.PASS:
        return all_hands

    valid = [h for h in all_hands if h.beats(last_hand)]
    return valid
