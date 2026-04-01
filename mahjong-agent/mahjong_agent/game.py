"""
麻将游戏引擎
实现完整的国标麻将对局流程
"""

from typing import List, Optional, Dict, Tuple, Callable
from mahjong_agent.tiles import Tile, TileSuit, TileSet, WIND_NAMES
from mahjong_agent.hand import Hand, Meld
from mahjong_agent.player import Player
from mahjong_agent.agent import MahjongAgent
from mahjong_agent.scorer import MahjongScorer
import random


class GameEvent:
    """游戏事件记录"""

    def __init__(self, event_type: str, player: int, data: dict = None):
        self.event_type = event_type
        self.player = player
        self.data = data or {}

    def __repr__(self):
        return f"[{self.event_type}] P{self.player}: {self.data}"


class MahjongGame:
    """
    国标麻将游戏引擎
    支持4人对局，AI Agent自动决策
    """

    def __init__(self, player_names: List[str] = None, seed: int = None):
        if seed is not None:
            random.seed(seed)

        names = player_names or ["东家AI", "南家AI", "西家AI", "北家AI"]
        self.players = [Player(names[i], i) for i in range(4)]
        self.agents: Dict[int, MahjongAgent] = {}

        self.wall: List[Tile] = []
        self.dead_wall: List[Tile] = []
        self.current_player = 0
        self.round_wind = 1  # 圈风：东
        self.turn_count = 0
        self.max_turns = 120

        self.events: List[GameEvent] = []
        self.game_log: List[str] = []
        self.winner: Optional[int] = None
        self.is_draw = False

        self.scorer = MahjongScorer()
        self.verbose = True

    def set_agent(self, seat: int, agent: Optional[MahjongAgent] = None):
        """设置AI Agent"""
        if agent is None:
            agent = MahjongAgent(self.players[seat])
        self.agents[seat] = agent
        self.players[seat].is_agent = True

    def setup_all_agents(self):
        """所有玩家设为AI"""
        for i in range(4):
            self.set_agent(i)

    def _log(self, msg: str):
        self.game_log.append(msg)
        if self.verbose:
            print(msg)

    def deal(self):
        """发牌"""
        self.wall = TileSet.create_shuffled_set()
        self.dead_wall = self.wall[-14:]
        self.wall = self.wall[:-14]

        self._log("\n🀄 开始发牌...")

        for seat in range(4):
            for _ in range(13):
                if self.wall:
                    tile = self.wall.pop()
                    self.players[seat].hand.add_tile(tile)

        for seat in range(4):
            while True:
                flowers = [t for t in self.players[seat].hand.tiles if t.suit == TileSuit.HUA]
                if not flowers:
                    break
                for f in flowers:
                    self.players[seat].hand.remove_tile(f)
                    self.players[seat].hand.flowers.append(f)
                    if self.wall:
                        new_tile = self.wall.pop()
                        self.players[seat].hand.add_tile(new_tile)

        for p in self.players:
            p.hand.sort()

        for seat in range(4):
            self._log(f"\n{self.players[seat].name} 手牌:")
            self._log(f"  {self.players[seat].hand.display()}")

    def play(self) -> dict:
        """
        执行完整对局
        返回对局结果
        """
        self.deal()
        self._log(f"\n{'='*60}")
        self._log(f"  🀄 对局开始！圈风: {WIND_NAMES[self.round_wind]}")
        self._log(f"{'='*60}")

        while not self._is_game_over():
            self._play_turn()

        return self._get_result()

    def _is_game_over(self) -> bool:
        if self.winner is not None:
            return True
        if self.is_draw:
            return True
        if len(self.wall) <= 14:
            self.is_draw = True
            self._log("\n🏁 牌墙摸完，流局！")
            return True
        if self.turn_count >= self.max_turns:
            self.is_draw = True
            self._log("\n🏁 达到最大轮次，流局！")
            return True
        return False

    def _play_turn(self):
        """执行一个回合"""
        self.turn_count += 1
        seat = self.current_player
        player = self.players[seat]

        if not self.wall:
            self.is_draw = True
            return

        tile = self.wall.pop()
        self.events.append(GameEvent("draw", seat, {"tile": str(tile)}))

        if tile.suit == TileSuit.HUA:
            player.hand.flowers.append(tile)
            self._log(f"  {player.name} 摸到花牌 {tile}，补花")
            if self.wall:
                tile = self.wall.pop()
            else:
                self.is_draw = True
                return

        player.hand.add_tile(tile)

        if seat in self.agents:
            agent = self.agents[seat]
            game_state = self._build_game_state(seat)

            action, action_tile = agent.decide_self_action(tile, game_state)

            if action == "hu":
                self._handle_win(seat, tile, is_self_draw=True)
                return
            elif action == "an_gang" and action_tile:
                player.do_an_gang(action_tile)
                agent.observe_meld(seat, player.hand.melds[-1])
                self._log(f"  {player.name} 暗杠 {action_tile}")
                if self.wall:
                    supplement = self.wall.pop()
                    player.hand.add_tile(supplement)
                return
            elif action == "discard" and action_tile:
                discard_tile = action_tile
            else:
                discard_tile = tile
        else:
            discard_tile = self._simple_ai_discard(player)

        player.discard(discard_tile)
        self.events.append(GameEvent("discard", seat, {"tile": str(discard_tile)}))

        if self.turn_count % 4 == 0 or self.verbose:
            shanten = player.hand.calculate_shanten()
            self._log(f"  回合{self.turn_count}: {player.name} 摸{tile} 打{discard_tile} (向听:{shanten})")

        for other_seat in self.agents:
            if other_seat != seat:
                self.agents[other_seat].observe_discard(seat, discard_tile)

        if not self._check_responses(seat, discard_tile):
            self.current_player = (self.current_player + 1) % 4

    def _check_responses(self, discard_seat: int, tile: Tile) -> bool:
        """检查其他玩家对打出牌的响应（胡>杠>碰>吃）"""
        for check_seat in range(4):
            if check_seat == discard_seat:
                continue
            seat = (discard_seat + check_seat) % 4
            if seat == discard_seat:
                continue
            player = self.players[seat]

            if player.can_hu(tile):
                if seat in self.agents:
                    agent = self.agents[seat]
                    test_tiles = player.hand.tiles + [tile]
                    temp_hand = Hand(test_tiles)
                    temp_hand.melds = player.hand.melds
                    fan, _ = self.scorer.calculate_fan(temp_hand, tile)
                    if fan >= 1:
                        self._handle_win(seat, tile, is_self_draw=False, from_player=discard_seat)
                        return True

        for check_offset in range(1, 4):
            seat = (discard_seat + check_offset) % 4
            player = self.players[seat]

            if seat in self.agents:
                agent = self.agents[seat]
                game_state = self._build_game_state(seat)
                action, action_tiles = agent.decide_action(tile, discard_seat, game_state)

                if action == "gang":
                    player.do_gang(tile, discard_seat)
                    self._log(f"  {player.name} 杠 {tile}")
                    self.current_player = seat
                    return True
                elif action == "pong":
                    player.do_pong(tile, discard_seat)
                    self._log(f"  {player.name} 碰 {tile}")
                    self.current_player = seat
                    return True
                elif action == "chi" and action_tiles:
                    player.do_chi(action_tiles, tile, discard_seat)
                    self._log(f"  {player.name} 吃 {tile}")
                    self.current_player = seat
                    return True

        return False

    def _handle_win(self, seat: int, win_tile: Tile,
                     is_self_draw: bool = False, from_player: int = -1):
        """处理胡牌"""
        self.winner = seat
        player = self.players[seat]

        if not is_self_draw:
            player.hand.add_tile(win_tile)

        self.scorer.is_self_draw = is_self_draw
        self.scorer.seat_wind = seat + 1
        self.scorer.round_wind = self.round_wind

        fan, fan_list = self.scorer.calculate_fan(player.hand, win_tile)

        win_type = "自摸" if is_self_draw else f"点炮(来自{self.players[from_player].name})"
        self._log(f"\n{'🎉'*20}")
        self._log(f"  🏆 {player.name} 胡牌！ ({win_type})")
        self._log(f"  和牌: {win_tile}")
        self._log(f"  {player.hand.display()}")
        self._log(f"  番数: {fan}番")
        for f in fan_list:
            self._log(f"    • {f.name}: {f.fan}番 {f.description}")
        self._log(f"{'🎉'*20}")

        if is_self_draw:
            score = (8 + fan) * 3
            player.score += score
            for i in range(4):
                if i != seat:
                    self.players[i].score -= (8 + fan)
        else:
            score = 8 * 3 + fan
            player.score += score
            self.players[from_player].score -= score

    def _simple_ai_discard(self, player: Player) -> Tile:
        """简单AI出牌策略（非Agent玩家使用）"""
        candidates = player.hand.get_discard_candidates()
        if candidates:
            return candidates[-1][0]
        return player.hand.tiles[-1]

    def _build_game_state(self, seat: int) -> dict:
        """构建当前游戏状态"""
        progress = 1 - len(self.wall) / 136
        opponents = []
        for i in range(4):
            if i != seat:
                opponents.append({
                    "seat": i,
                    "discards": self.players[i].discards,
                    "melds": self.players[i].hand.melds,
                    "tile_count": len(self.players[i].hand.tiles),
                })
        return {
            "progress": progress,
            "opponents": opponents,
            "round_wind": self.round_wind,
            "turn": self.turn_count,
            "wall_remaining": len(self.wall),
        }

    def _get_result(self) -> dict:
        """获取对局结果"""
        result = {
            "winner": self.winner,
            "is_draw": self.is_draw,
            "turns": self.turn_count,
            "scores": {p.name: p.score for p in self.players},
            "events_count": len(self.events),
        }

        if self.winner is not None:
            winner = self.players[self.winner]
            result["winner_name"] = winner.name
            result["winner_hand"] = TileSet.tiles_to_str(winner.hand.tiles)

        return result

    def get_game_summary(self) -> str:
        """获取对局总结"""
        lines = []
        lines.append(f"\n{'='*60}")
        lines.append(f"  📊 对局总结")
        lines.append(f"{'='*60}")
        lines.append(f"  总回合数: {self.turn_count}")
        lines.append(f"  剩余牌墙: {len(self.wall)}张")

        if self.winner is not None:
            winner = self.players[self.winner]
            lines.append(f"  🏆 赢家: {winner.name}")
        else:
            lines.append(f"  结果: 流局")

        lines.append(f"\n  📈 最终分数:")
        sorted_players = sorted(self.players, key=lambda p: -p.score)
        for i, p in enumerate(sorted_players):
            medal = ["🥇", "🥈", "🥉", "  "][i]
            lines.append(f"    {medal} {p.name}: {p.score:+d}分")

        for seat, agent in self.agents.items():
            lines.append(f"\n  🤖 {self.players[seat].name} Agent分析:")
            lines.append(agent.get_analysis_report())

        lines.append(f"\n{'='*60}")
        return "\n".join(lines)
