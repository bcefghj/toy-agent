"""
麻将AI决策引擎
基于向听数分析、牌效率、危险度评估和蒙特卡洛模拟的智能Agent
"""

from typing import List, Optional, Dict, Tuple
from mahjong_agent.tiles import Tile, TileSuit, TileSet
from mahjong_agent.hand import Hand, Meld
from mahjong_agent.player import Player
from mahjong_agent.scorer import MahjongScorer, FanResult
import random
import copy


class TileTracker:
    """全局牌跟踪器 - 跟踪已知的牌信息"""

    def __init__(self):
        self.visible_tiles: Dict[int, int] = {}  # tile_id -> count
        self.total_tiles = {tid: 4 for tid in self._all_tile_ids()}
        for tid in range(51, 59):
            self.total_tiles[tid] = 1

    def _all_tile_ids(self) -> List[int]:
        ids = []
        for v in range(1, 10):
            ids.extend([v, 10+v, 20+v])
        for v in range(1, 5):
            ids.append(30+v)
        for v in range(1, 4):
            ids.append(40+v)
        return ids

    def mark_visible(self, tile: Tile):
        tid = tile.id
        self.visible_tiles[tid] = self.visible_tiles.get(tid, 0) + 1

    def remaining_count(self, tile: Tile) -> int:
        tid = tile.id
        total = self.total_tiles.get(tid, 0)
        visible = self.visible_tiles.get(tid, 0)
        return max(0, total - visible)

    def remaining_ratio(self, tile: Tile) -> float:
        total = sum(self.total_tiles.get(tid, 0) for tid in self._all_tile_ids())
        visible = sum(self.visible_tiles.get(tid, 0) for tid in self._all_tile_ids())
        remaining = max(1, total - visible)
        return self.remaining_count(tile) / remaining


class DangerEvaluator:
    """危险度评估器"""

    def __init__(self, tracker: TileTracker):
        self.tracker = tracker

    def evaluate_danger(self, tile: Tile, target_discards: List[Tile],
                        target_melds: List[Meld], game_progress: float) -> float:
        """
        评估打出某张牌的危险度 (0~1)
        考虑：牌的种类、对手舍牌规律、游戏进度等
        """
        danger = 0.0

        if tile.is_honor_tile:
            visible = self.tracker.visible_tiles.get(tile.id, 0)
            if visible >= 3:
                danger = 0.05
            elif visible >= 2:
                danger = 0.1
            elif visible >= 1:
                danger = 0.15
            else:
                danger = 0.25
        else:
            if tile.is_terminal:
                danger = 0.15
            elif tile.value in (2, 8):
                danger = 0.2
            elif tile.value in (3, 7):
                danger = 0.25
            else:
                danger = 0.35

        if tile in target_discards:
            danger *= 0.3

        late_game = max(0, game_progress - 0.5) * 2
        danger = danger * (1 + late_game * 0.5)

        for meld in target_melds:
            if meld.meld_type == "pong":
                if tile.is_number_tile and meld.tiles[0].is_number_tile:
                    if tile.suit == meld.tiles[0].suit:
                        if abs(tile.value - meld.tiles[0].value) <= 3:
                            danger *= 1.3

        return min(1.0, danger)


class MahjongAgent:
    """
    麻将AI Agent
    
    决策策略：
    1. 进攻模式：向听数低时，最大化牌效率（进张数）
    2. 防守模式：危险度高时，选择安全牌
    3. 平衡模式：综合考虑进攻和防守
    """

    def __init__(self, player: Player):
        self.player = player
        self.player.is_agent = True
        self.tracker = TileTracker()
        self.danger_eval = DangerEvaluator(self.tracker)
        self.scorer = MahjongScorer()

        self.aggression = 0.7  # 进攻倾向 (0~1)
        self.monte_carlo_samples = 100
        self.strategy_log: List[str] = []

    def observe_discard(self, player_seat: int, tile: Tile):
        """观察打牌"""
        self.tracker.mark_visible(tile)

    def observe_meld(self, player_seat: int, meld: Meld):
        """观察副露"""
        for t in meld.tiles:
            self.tracker.mark_visible(t)

    def observe_own_tiles(self):
        """标记自己手牌为已知"""
        for t in self.player.hand.tiles:
            pass  # 手牌不算visible

    def decide_discard(self, game_state: dict) -> Tuple[Tile, str]:
        """
        决定打哪张牌
        返回: (选择的牌, 决策理由)
        """
        hand = self.player.hand
        shanten = hand.calculate_shanten()

        self.strategy_log.append(f"\n--- 决策分析 ---")
        self.strategy_log.append(f"当前向听数: {shanten}")

        if shanten == -1:
            return hand.tiles[0], "已经胡牌"

        candidates = hand.get_discard_candidates()
        game_progress = game_state.get("progress", 0.5)
        opponents = game_state.get("opponents", [])

        scored_candidates = []
        for tile, tile_shanten, useful_tiles in candidates:
            score = self._evaluate_discard(
                tile, tile_shanten, useful_tiles,
                game_progress, opponents
            )
            scored_candidates.append((tile, score, tile_shanten, useful_tiles))

        scored_candidates.sort(key=lambda x: -x[1])

        best = scored_candidates[0]
        tile, score, tile_shanten, useful = best

        acceptance_count = sum(
            self.tracker.remaining_count(t) for t in useful
        )

        reason_parts = [
            f"向听数{tile_shanten}",
            f"进张{len(useful)}种{acceptance_count}枚",
        ]

        if shanten <= 1:
            reason_parts.append("进攻优先")
        elif game_progress > 0.7:
            reason_parts.append("注意防守")

        reason = f"打{tile} | {' | '.join(reason_parts)}"
        self.strategy_log.append(f"决策: {reason}")

        return tile, reason

    def _evaluate_discard(self, tile: Tile, shanten: int,
                          useful_tiles: List[Tile],
                          game_progress: float,
                          opponents: List[dict]) -> float:
        """
        综合评估打出某张牌的价值
        核心原则：向听数最优先，其次是进张数
        """
        efficiency_score = 0
        for ut in useful_tiles:
            remaining = self.tracker.remaining_count(ut)
            efficiency_score += remaining

        # 向听数是最重要的因素，每级差距1000分
        shanten_score = (8 - shanten) * 1000

        # 进张效率作为同向听数内的细分排序
        total_score = shanten_score + efficiency_score

        # 防守微调：游戏后期稍微考虑安全性
        if game_progress > 0.7:
            danger_scores = []
            for opp in opponents:
                danger = self.danger_eval.evaluate_danger(
                    tile,
                    opp.get("discards", []),
                    opp.get("melds", []),
                    game_progress
                )
                danger_scores.append(danger)
            if danger_scores:
                avg_danger = sum(danger_scores) / len(danger_scores)
                total_score -= avg_danger * 50

        return total_score

    def decide_action(self, tile: Tile, from_player: int,
                      game_state: dict) -> Tuple[str, Optional[List[Tile]]]:
        """
        决定对别人打出的牌的操作
        返回: (动作类型, 相关牌)
        动作类型: "hu" / "gang" / "pong" / "chi" / "pass"
        """
        if self.player.can_hu(tile):
            test_tiles = self.player.hand.tiles + [tile]
            temp_hand = Hand(test_tiles)
            temp_hand.melds = self.player.hand.melds
            fan, fan_list = self.scorer.calculate_fan(temp_hand, tile)
            if fan >= 1:
                self.strategy_log.append(f"胡牌！{fan}番 {fan_list}")
                return "hu", None

        if self.player.can_gang(tile):
            shanten = self.player.hand.calculate_shanten()
            if shanten <= 2:
                self.strategy_log.append(f"杠{tile}，当前向听数较低")
                return "gang", None

        if self.player.can_pong(tile):
            current_shanten = self.player.hand.calculate_shanten()
            temp_hand = Hand([t for t in self.player.hand.tiles])
            temp_hand.melds = list(self.player.hand.melds)
            removed = 0
            new_tiles = []
            for t in temp_hand.tiles:
                if t == tile and removed < 2:
                    removed += 1
                else:
                    new_tiles.append(t)
            temp_hand.tiles = new_tiles
            temp_hand.melds.append(Meld("pong", [tile]*3, from_player))
            new_shanten = temp_hand.calculate_shanten()

            if new_shanten <= current_shanten:
                self.strategy_log.append(f"碰{tile}，向听数从{current_shanten}变为{new_shanten}")
                return "pong", None

        chi_options = self.player.can_chi(tile)
        if chi_options and (from_player + 1) % 4 == self.player.seat:
            current_shanten = self.player.hand.calculate_shanten()
            best_chi = None
            best_shanten = current_shanten + 1
            for chi_tiles in chi_options:
                temp_hand = Hand([t for t in self.player.hand.tiles])
                temp_hand.melds = list(self.player.hand.melds)
                for t in chi_tiles:
                    if t != tile:
                        temp_hand.remove_tile(t)
                temp_hand.melds.append(Meld("chi", sorted(chi_tiles), from_player))
                new_shanten = temp_hand.calculate_shanten()
                if new_shanten < best_shanten:
                    best_shanten = new_shanten
                    best_chi = chi_tiles

            if best_chi and best_shanten <= current_shanten:
                self.strategy_log.append(f"吃{tile}，组成{best_chi}")
                return "chi", best_chi

        return "pass", None

    def decide_self_action(self, drawn_tile: Tile,
                           game_state: dict) -> Tuple[str, Optional[Tile]]:
        """
        摸牌后的决策
        返回: (动作, 打出的牌/None)
        """
        if self.player.can_hu():
            temp_hand = Hand(list(self.player.hand.tiles))
            temp_hand.melds = self.player.hand.melds
            self.scorer.is_self_draw = True
            fan, fan_list = self.scorer.calculate_fan(temp_hand)
            if fan >= 1:
                self.strategy_log.append(f"自摸胡牌！{fan}番")
                return "hu", None

        an_gangs = self.player.can_an_gang()
        if an_gangs:
            for gang_tile in an_gangs:
                shanten = self.player.hand.calculate_shanten()
                if shanten <= 2:
                    self.strategy_log.append(f"暗杠{gang_tile}")
                    return "an_gang", gang_tile

        discard, reason = self.decide_discard(game_state)
        self.strategy_log.append(f"摸{drawn_tile} -> {reason}")
        return "discard", discard

    def get_analysis_report(self) -> str:
        """获取AI分析报告"""
        hand = self.player.hand
        shanten = hand.calculate_shanten()

        report = []
        report.append(f"\n{'='*60}")
        report.append(f"  🀄 麻将Agent分析报告")
        report.append(f"{'='*60}")
        report.append(f"\n📋 手牌状态:")
        report.append(f"  {hand.display()}")
        report.append(f"\n📊 向听分析:")
        report.append(f"  当前向听数: {shanten}")

        if shanten == -1:
            report.append(f"  ✅ 已和牌！")
        elif shanten == 0:
            waiting = hand.get_waiting_tiles()
            report.append(f"  🎯 听牌中！")
            report.append(f"  听: {TileSet.tiles_to_str(waiting)}")
            total_remaining = sum(self.tracker.remaining_count(t) for t in waiting)
            report.append(f"  剩余枚数: {total_remaining}枚")
        else:
            report.append(f"  距离听牌还需{shanten}步")

        report.append(f"\n🎯 打牌建议:")
        candidates = hand.get_discard_candidates()
        for i, (tile, s, useful) in enumerate(candidates[:5]):
            acceptance = sum(self.tracker.remaining_count(t) for t in useful)
            emoji = "⭐" if i == 0 else "  "
            report.append(f"  {emoji} 打{tile}: 向听{s}, 进张{len(useful)}种{acceptance}枚")
            if useful:
                report.append(f"      进张: {TileSet.tiles_to_str(useful[:8])}")

        if self.strategy_log:
            report.append(f"\n📝 决策日志 (最近5条):")
            for log in self.strategy_log[-5:]:
                report.append(f"  {log}")

        report.append(f"\n{'='*60}")
        return "\n".join(report)
