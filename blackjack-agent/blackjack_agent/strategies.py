"""21点AI策略集合。

包含：
- RandomStrategy: 随机策略（基线对照）
- BasicStrategy: 完整基本策略表（业界标准）
- HiLoCountingStrategy: Hi-Lo算牌策略
- MonteCarloStrategy: 蒙特卡洛强化学习策略
"""

import random
import pickle
from abc import ABC, abstractmethod
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from .card import Card, Shoe, HILO_VALUES
from .hand import Hand


class Action:
    HIT = "hit"
    STAND = "stand"
    DOUBLE = "double"
    SPLIT = "split"
    SURRENDER = "surrender"
    INSURANCE = "insurance"


class BaseStrategy(ABC):
    """策略基类。"""

    @abstractmethod
    def decide(self, hand: Hand, dealer_upcard: Card, **kwargs) -> str:
        pass

    def get_bet(self, min_bet: float = 10, max_bet: float = 500, **kwargs) -> float:
        return min_bet

    def should_insure(self, hand: Hand, dealer_upcard: Card, **kwargs) -> bool:
        return False

    def notify_card(self, card: Card):
        """通知策略一张新牌被发出（用于算牌）。"""
        pass

    def notify_reshuffle(self):
        """通知策略重新洗牌。"""
        pass

    @property
    def name(self) -> str:
        return self.__class__.__name__


class RandomStrategy(BaseStrategy):
    """随机策略，作为基线对照。"""

    def decide(self, hand: Hand, dealer_upcard: Card, **kwargs) -> str:
        choices = [Action.HIT, Action.STAND]
        if hand.can_double:
            choices.append(Action.DOUBLE)
        if hand.can_split:
            choices.append(Action.SPLIT)
        return random.choice(choices)


# ============================================================
# 基本策略表（来源: Wizard of Odds, 6副牌, 庄家站软17）
# ============================================================

def _dealer_index(upcard: Card) -> int:
    """将庄家明牌映射为索引 (2=0, 3=1, ..., 10=8, A=9)。"""
    if upcard.rank == "A":
        return 9
    return min(upcard.value, 10) - 2


# H=Hit, S=Stand, D=Double(otherwise Hit), Ds=Double(otherwise Stand), Rh=Surrender(otherwise Hit)
# 硬手策略表 [玩家点数 5-21][庄家明牌 2-A]
HARD_TABLE = {
    5:  "HHHHHHHHHH",
    6:  "HHHHHHHHHH",
    7:  "HHHHHHHHHH",
    8:  "HHHHHHHHHH",
    9:  "HHDDDHHHHH",
    10: "DDDDDDDDHH",
    11: "DDDDDDDDDH",
    12: "HHSSSHHHHH",
    13: "SSSSSHHHHH",
    14: "SSSSSHHHHH",
    15: "SSSSSHHHRH",
    16: "SSSSSHHRRR",
    17: "SSSSSSSSSS",
    18: "SSSSSSSSSS",
    19: "SSSSSSSSSS",
    20: "SSSSSSSSSS",
    21: "SSSSSSSSSS",
}

# 软手策略表 [软手总点数 13-21][庄家明牌 2-A]
SOFT_TABLE = {
    13: "HHHDDHHHHH",  # A,2
    14: "HHHDDHHHHH",  # A,3
    15: "HHHDDHHHH H",  # A,4
    16: "HHDDDHHHH H",  # A,5
    17: "HHDDDHHHHH",  # A,6
    18: "SDDDDSSHH H",  # A,7
    19: "SSSSSSSSSS",  # A,8
    20: "SSSSSSSSSS",  # A,9
    21: "SSSSSSSSSS",  # A,10/BJ
}

# 分牌策略表 [对子牌面][庄家明牌 2-A] Y=Split, N=No
PAIR_TABLE = {
    "A": "YYYYYYYYYY",
    "2": "YYYYYYYNNV",
    "3": "YYYYYYYNNV",
    "4": "NNNYYNNNN N",
    "5": "NNNNNNNNNN",
    "6": "YYYYYNNNN N",
    "7": "YYYYYYNNNN",
    "8": "YYYYYYYYYY",
    "9": "YYYYYNYYNN",
    "10": "NNNNNNNNNN",
    "J":  "NNNNNNNNNN",
    "Q":  "NNNNNNNNNN",
    "K":  "NNNNNNNNNN",
}


class BasicStrategy(BaseStrategy):
    """
    完整基本策略 (Basic Strategy)。

    基于6副牌、庄家站软17的标准规则。
    通过数百万次模拟验证，能将庄家优势降到约0.5%。
    """

    def decide(self, hand: Hand, dealer_upcard: Card, **kwargs) -> str:
        di = _dealer_index(dealer_upcard)

        # 分牌决策
        if hand.can_split:
            pair_rank = hand.pair_rank
            table_entry = PAIR_TABLE.get(pair_rank, "NNNNNNNNNN")
            clean = table_entry.replace(" ", "")
            if di < len(clean) and clean[di] == "Y":
                return Action.SPLIT

        # 软手决策
        if hand.is_soft and hand.value in SOFT_TABLE:
            table_entry = SOFT_TABLE[hand.value]
            clean = table_entry.replace(" ", "")
            if di < len(clean):
                code = clean[di]
                return self._decode_soft(code, hand)

        # 硬手决策
        player_val = min(max(hand.value, 5), 21)
        table_entry = HARD_TABLE.get(player_val, "HHHHHHHHHH")
        clean = table_entry.replace(" ", "")
        if di < len(clean):
            code = clean[di]
            return self._decode_hard(code, hand)

        return Action.HIT

    def _decode_hard(self, code: str, hand: Hand) -> str:
        if code == "H":
            return Action.HIT
        elif code == "S":
            return Action.STAND
        elif code == "D":
            return Action.DOUBLE if hand.can_double else Action.HIT
        elif code == "R":
            if hand.can_double:
                return Action.SURRENDER
            return Action.HIT
        return Action.HIT

    def _decode_soft(self, code: str, hand: Hand) -> str:
        if code == "H":
            return Action.HIT
        elif code == "S":
            return Action.STAND
        elif code == "D":
            return Action.DOUBLE if hand.can_double else Action.HIT
        return Action.HIT


class HiLoCountingStrategy(BaseStrategy):
    """
    Hi-Lo 算牌策略。

    在基本策略的基础上，使用Hi-Lo计数系统：
    - 2-6: +1（小牌，对庄家有利）
    - 7-9: 0（中性牌）
    - 10,J,Q,K,A: -1（大牌，对玩家有利）

    真实计数 = 累计计数 / 剩余牌副数
    根据真实计数调整下注和决策。
    """

    def __init__(self):
        self._running_count = 0
        self._cards_seen = 0
        self._num_decks = 6
        self._basic = BasicStrategy()

    @property
    def running_count(self) -> int:
        return self._running_count

    @property
    def true_count(self) -> float:
        decks_remaining = max((self._num_decks * 52 - self._cards_seen) / 52.0, 0.5)
        return self._running_count / decks_remaining

    def notify_card(self, card: Card):
        self._running_count += card.hilo_value
        self._cards_seen += 1

    def notify_reshuffle(self):
        self._running_count = 0
        self._cards_seen = 0

    def get_bet(self, min_bet: float = 10, max_bet: float = 500, **kwargs) -> float:
        tc = self.true_count
        if tc <= 1:
            return min_bet
        elif tc <= 2:
            return min_bet * 2
        elif tc <= 3:
            return min_bet * 4
        elif tc <= 4:
            return min_bet * 8
        else:
            return min(min_bet * 12, max_bet)

    def should_insure(self, hand: Hand, dealer_upcard: Card, **kwargs) -> bool:
        return self.true_count >= 3

    def decide(self, hand: Hand, dealer_upcard: Card, **kwargs) -> str:
        tc = self.true_count
        basic_action = self._basic.decide(hand, dealer_upcard)

        # 根据真实计数偏离基本策略
        di = _dealer_index(dealer_upcard)
        player_val = hand.value

        # 经典偏离（Illustrious 18 的核心部分）
        if not hand.is_soft:
            # 16 vs 10: TC >= 0 时站牌
            if player_val == 16 and di == 8 and tc >= 0:
                return Action.STAND
            # 15 vs 10: TC >= 4 时站牌
            if player_val == 15 and di == 8 and tc >= 4:
                return Action.STAND
            # 12 vs 2: TC >= 4 时站牌
            if player_val == 12 and di == 0 and tc >= 4:
                return Action.STAND
            # 12 vs 3: TC >= 2 时站牌
            if player_val == 12 and di == 1 and tc >= 2:
                return Action.STAND
            # 13 vs 2: TC < -1 时要牌
            if player_val == 13 and di == 0 and tc < -1:
                return Action.HIT
            # 10 vs 10: TC >= 4 时加倍
            if player_val == 10 and di == 8 and tc >= 4:
                return Action.DOUBLE if hand.can_double else Action.HIT
            # 10 vs A: TC >= 4 时加倍
            if player_val == 10 and di == 9 and tc >= 4:
                return Action.DOUBLE if hand.can_double else Action.HIT

        return basic_action


class MonteCarloStrategy(BaseStrategy):
    """
    蒙特卡洛强化学习策略。

    通过大量模拟学习最优策略。
    使用 First-Visit MC 方法估计状态-动作值函数。
    支持训练和加载预训练模型。
    """

    def __init__(self, epsilon: float = 0.1):
        self.epsilon = epsilon
        self.q_table: Dict[Tuple, Dict[str, float]] = defaultdict(
            lambda: defaultdict(float)
        )
        self.visit_count: Dict[Tuple, Dict[str, int]] = defaultdict(
            lambda: defaultdict(int)
        )
        self._basic = BasicStrategy()

    def _get_state(self, hand: Hand, dealer_upcard: Card) -> Tuple:
        return (hand.value, hand.is_soft, dealer_upcard.value, hand.is_pair)

    def decide(self, hand: Hand, dealer_upcard: Card, **kwargs) -> str:
        state = self._get_state(hand, dealer_upcard)

        if state not in self.q_table or not self.q_table[state]:
            return self._basic.decide(hand, dealer_upcard)

        if random.random() < self.epsilon:
            actions = [Action.HIT, Action.STAND]
            if hand.can_double:
                actions.append(Action.DOUBLE)
            return random.choice(actions)

        q_values = self.q_table[state]
        available = {a: v for a, v in q_values.items() if self._is_available(a, hand)}
        if not available:
            return self._basic.decide(hand, dealer_upcard)
        return max(available, key=available.get)

    def _is_available(self, action: str, hand: Hand) -> bool:
        if action == Action.DOUBLE:
            return hand.can_double
        if action == Action.SPLIT:
            return hand.can_split
        return True

    def update(self, episode: List[Tuple[Tuple, str, float]]):
        """用一个episode更新Q表。"""
        visited = set()
        G = 0
        for state, action, reward in reversed(episode):
            G = reward + 0.95 * G
            if (state, action) not in visited:
                visited.add((state, action))
                self.visit_count[state][action] += 1
                n = self.visit_count[state][action]
                old_q = self.q_table[state][action]
                self.q_table[state][action] = old_q + (G - old_q) / n

    def save(self, filepath: str):
        data = {
            "q_table": dict(self.q_table),
            "visit_count": dict(self.visit_count),
        }
        with open(filepath, "wb") as f:
            pickle.dump(data, f)

    def load(self, filepath: str):
        with open(filepath, "rb") as f:
            data = pickle.load(f)
        self.q_table = defaultdict(lambda: defaultdict(float), data["q_table"])
        self.visit_count = defaultdict(lambda: defaultdict(int), data["visit_count"])
