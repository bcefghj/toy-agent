"""蒙特卡洛策略训练器。"""

import time
from typing import List, Tuple

from .card import Card, Shoe
from .hand import Hand
from .strategies import MonteCarloStrategy, Action


class MonteCarloTrainer:
    """训练蒙特卡洛策略。"""

    def __init__(self, num_decks: int = 6):
        self.num_decks = num_decks

    def train(
        self,
        strategy: MonteCarloStrategy,
        num_episodes: int = 500000,
        progress_interval: int = 50000,
    ) -> MonteCarloStrategy:
        """
        训练蒙特卡洛策略。

        通过模拟大量完整的21点游戏，使用First-Visit MC方法
        学习每个状态-动作对的期望回报。
        """
        print(f"开始蒙特卡洛训练 ({num_episodes} 轮)...")
        start = time.time()
        shoe = Shoe(self.num_decks)

        for ep in range(1, num_episodes + 1):
            if shoe.needs_reshuffle():
                shoe.reshuffle()

            episode = self._play_episode(shoe, strategy)
            strategy.update(episode)

            if progress_interval > 0 and ep % progress_interval == 0:
                elapsed = time.time() - start
                states = len(strategy.q_table)
                print(
                    f"  [{ep:>8}/{num_episodes}] "
                    f"状态数: {states}  "
                    f"({ep / elapsed:.0f} 轮/秒)"
                )

        elapsed = time.time() - start
        print(f"训练完成！耗时 {elapsed:.1f}秒，学习了 {len(strategy.q_table)} 个状态")
        return strategy

    def _play_episode(
        self, shoe: Shoe, strategy: MonteCarloStrategy
    ) -> List[Tuple[Tuple, str, float]]:
        """执行一局游戏，返回 (state, action, reward) 序列。"""
        player = Hand()
        dealer = Hand()

        player.add_card(shoe.deal())
        dealer.add_card(shoe.deal())
        player.add_card(shoe.deal())
        dealer.add_card(shoe.deal())

        dealer_upcard = dealer.cards[0]

        # 检查21点
        if player.is_blackjack:
            if dealer.is_blackjack:
                return []
            return []  # 自然21点不用于训练

        episode = []
        state = self._get_state(player, dealer_upcard)

        # 玩家行动
        while not player.is_finished:
            action = strategy.decide(player, dealer_upcard)

            if action == Action.DOUBLE and not player.can_double:
                action = Action.HIT
            if action == Action.SPLIT:
                action = Action.HIT  # 训练时简化，不处理分牌

            episode.append((state, action, 0))

            if action == Action.HIT:
                player.add_card(shoe.deal())
            elif action == Action.STAND:
                player.is_stood = True
            elif action == Action.DOUBLE:
                player.is_doubled = True
                player.add_card(shoe.deal())
                player.is_stood = True

            state = self._get_state(player, dealer_upcard)

        # 玩家爆牌
        if player.is_busted:
            reward = -1.0
            if player.is_doubled:
                reward = -2.0
            if episode:
                s, a, _ = episode[-1]
                episode[-1] = (s, a, reward)
            return episode

        # 庄家行动
        while dealer.value < 17:
            dealer.add_card(shoe.deal())

        # 结算
        if dealer.is_busted:
            reward = 1.0
        elif player.value > dealer.value:
            reward = 1.0
        elif player.value < dealer.value:
            reward = -1.0
        else:
            reward = 0.0

        if player.is_doubled:
            reward *= 2.0

        if episode:
            s, a, _ = episode[-1]
            episode[-1] = (s, a, reward)

        return episode

    def _get_state(self, hand: Hand, dealer_upcard: Card) -> Tuple:
        return (hand.value, hand.is_soft, dealer_upcard.value, hand.is_pair)
