"""21点游戏引擎。

实现完整的赌场21点规则：
- 多副牌靴
- 分牌（含再分牌）
- 加倍下注
- 投降
- 保险
- 庄家站软17
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from .card import Card, Shoe
from .hand import Hand
from .strategies import BaseStrategy, Action


@dataclass
class RoundResult:
    player_hands: List[Hand]
    dealer_hand: Hand
    payoffs: List[float]
    total_payoff: float
    actions_taken: List[List[str]]
    is_blackjack: bool = False
    insurance_payoff: float = 0


class BlackjackGame:
    """21点游戏引擎。"""

    def __init__(
        self,
        num_decks: int = 6,
        penetration: float = 0.75,
        min_bet: float = 10,
        max_bet: float = 500,
        blackjack_pays: float = 1.5,
        dealer_hits_soft17: bool = False,
        allow_surrender: bool = True,
        allow_double_after_split: bool = True,
        max_splits: int = 3,
    ):
        self.shoe = Shoe(num_decks, penetration)
        self.min_bet = min_bet
        self.max_bet = max_bet
        self.blackjack_pays = blackjack_pays
        self.dealer_hits_soft17 = dealer_hits_soft17
        self.allow_surrender = allow_surrender
        self.allow_double_after_split = allow_double_after_split
        self.max_splits = max_splits
        self._observers: List[BaseStrategy] = []

    def add_observer(self, strategy: BaseStrategy):
        """添加观察者（用于算牌策略跟踪所有发出的牌）。"""
        self._observers.append(strategy)

    def _deal_card(self, hand: Optional[Hand] = None) -> Card:
        card = self.shoe.deal()
        if hand:
            hand.add_card(card)
        for obs in self._observers:
            obs.notify_card(card)
        return card

    def _check_reshuffle(self):
        if self.shoe.needs_reshuffle():
            self.shoe.reshuffle()
            for obs in self._observers:
                obs.notify_reshuffle()

    def play_round(self, strategy: BaseStrategy, verbose: bool = False) -> RoundResult:
        """执行一轮完整的21点游戏。"""
        self._check_reshuffle()

        bet = strategy.get_bet(self.min_bet, self.max_bet)
        bet = max(self.min_bet, min(bet, self.max_bet))

        # 发初始牌
        player_hand = Hand()
        player_hand.bet = bet
        dealer_hand = Hand()

        self._deal_card(player_hand)
        self._deal_card(dealer_hand)
        self._deal_card(player_hand)
        self._deal_card(dealer_hand)

        dealer_upcard = dealer_hand.cards[0]

        if verbose:
            print(f"下注: ${bet:.0f}")
            print(f"玩家: {player_hand}")
            print(f"庄家: [{dealer_upcard}] [?]")

        # 检查庄家是否有21点（暗牌检查）
        dealer_bj = dealer_hand.is_blackjack
        player_bj = player_hand.is_blackjack

        # 保险（庄家明牌为A时）
        insurance_payoff = 0
        if dealer_upcard.is_ace:
            if strategy.should_insure(player_hand, dealer_upcard):
                insurance_bet = bet / 2
                if dealer_bj:
                    insurance_payoff = insurance_bet * 2
                else:
                    insurance_payoff = -insurance_bet

        # 双方都是21点
        if player_bj and dealer_bj:
            if verbose:
                print(f"庄家: {dealer_hand}")
                print("双方21点，平局！")
            return RoundResult(
                player_hands=[player_hand],
                dealer_hand=dealer_hand,
                payoffs=[0],
                total_payoff=insurance_payoff,
                actions_taken=[["blackjack"]],
                is_blackjack=True,
                insurance_payoff=insurance_payoff,
            )

        # 玩家21点
        if player_bj:
            payoff = bet * self.blackjack_pays
            if verbose:
                print(f"庄家: {dealer_hand}")
                print(f"21点！赢 ${payoff:.0f}")
            return RoundResult(
                player_hands=[player_hand],
                dealer_hand=dealer_hand,
                payoffs=[payoff],
                total_payoff=payoff + insurance_payoff,
                actions_taken=[["blackjack"]],
                is_blackjack=True,
                insurance_payoff=insurance_payoff,
            )

        # 庄家21点
        if dealer_bj:
            if verbose:
                print(f"庄家: {dealer_hand}")
                print(f"庄家21点！输 ${bet:.0f}")
            return RoundResult(
                player_hands=[player_hand],
                dealer_hand=dealer_hand,
                payoffs=[-bet],
                total_payoff=-bet + insurance_payoff,
                actions_taken=[["dealer_blackjack"]],
                insurance_payoff=insurance_payoff,
            )

        # 玩家行动
        hands = [player_hand]
        all_actions: List[List[str]] = [[]]
        split_count = 0

        i = 0
        while i < len(hands):
            hand = hands[i]
            while not hand.is_finished:
                action = strategy.decide(hand, dealer_upcard)

                # 验证动作合法性
                if action == Action.SPLIT and (not hand.can_split or split_count >= self.max_splits):
                    action = Action.HIT
                if action == Action.DOUBLE and not hand.can_double:
                    action = Action.HIT
                if action == Action.DOUBLE and hand.is_split and not self.allow_double_after_split:
                    action = Action.HIT
                if action == Action.SURRENDER and (not self.allow_surrender or len(hand.cards) != 2):
                    action = Action.HIT

                all_actions[i].append(action)

                if action == Action.HIT:
                    self._deal_card(hand)
                    if verbose:
                        print(f"  要牌 → {hand}")

                elif action == Action.STAND:
                    hand.is_stood = True
                    if verbose:
                        print(f"  停牌 @ {hand.value}")

                elif action == Action.DOUBLE:
                    hand.is_doubled = True
                    hand.bet *= 2
                    self._deal_card(hand)
                    hand.is_stood = True
                    if verbose:
                        print(f"  加倍 → {hand}")

                elif action == Action.SPLIT:
                    split_count += 1
                    new_hand = Hand()
                    new_hand.bet = hand.bet
                    new_hand.is_split = True
                    hand.is_split = True
                    new_hand.add_card(hand.cards.pop())
                    self._deal_card(hand)
                    self._deal_card(new_hand)
                    hands.append(new_hand)
                    all_actions.append([])
                    if verbose:
                        print(f"  分牌 → 手1: {hand} | 手2: {new_hand}")

                elif action == Action.SURRENDER:
                    hand.is_surrendered = True
                    if verbose:
                        print(f"  投降")

            i += 1

        # 庄家行动
        all_busted = all(h.is_busted or h.is_surrendered for h in hands)
        if not all_busted:
            if verbose:
                print(f"庄家翻牌: {dealer_hand}")
            while self._dealer_should_hit(dealer_hand):
                self._deal_card(dealer_hand)
                if verbose:
                    print(f"  庄家要牌 → {dealer_hand}")
            if verbose:
                if dealer_hand.is_busted:
                    print("  庄家爆牌！")
                else:
                    print(f"  庄家停牌 @ {dealer_hand.value}")

        # 结算
        payoffs = []
        for hand in hands:
            if hand.is_surrendered:
                payoffs.append(-hand.bet / 2)
            elif hand.is_busted:
                payoffs.append(-hand.bet)
            elif dealer_hand.is_busted:
                payoffs.append(hand.bet)
            elif hand.value > dealer_hand.value:
                payoffs.append(hand.bet)
            elif hand.value < dealer_hand.value:
                payoffs.append(-hand.bet)
            else:
                payoffs.append(0)

        total = sum(payoffs) + insurance_payoff

        if verbose:
            print(f"结果: {'赢' if total > 0 else '输' if total < 0 else '平'} ${abs(total):.0f}")
            print("-" * 40)

        return RoundResult(
            player_hands=hands,
            dealer_hand=dealer_hand,
            payoffs=payoffs,
            total_payoff=total,
            actions_taken=all_actions,
            insurance_payoff=insurance_payoff,
        )

    def _dealer_should_hit(self, hand: Hand) -> bool:
        if hand.value < 17:
            return True
        if self.dealer_hits_soft17 and hand.value == 17 and hand.is_soft:
            return True
        return False
