"""
玩家模块
管理玩家状态、操作和信息
"""

from typing import List, Optional, Dict
from mahjong_agent.tiles import Tile, TileSuit, TileSet, WIND_NAMES
from mahjong_agent.hand import Hand, Meld


class Player:
    """麻将玩家"""

    def __init__(self, name: str, seat: int):
        self.name = name
        self.seat = seat  # 0=东 1=南 2=西 3=北
        self.hand = Hand()
        self.discards: List[Tile] = []
        self.score = 0
        self.is_riichi = False
        self.is_agent = False

    @property
    def seat_wind_name(self) -> str:
        return WIND_NAMES.get(self.seat + 1, "?")

    def draw(self, tile: Tile):
        """摸牌"""
        if tile.suit == TileSuit.HUA:
            self.hand.flowers.append(tile)
            return False  # 需要补花
        self.hand.add_tile(tile)
        return True

    def discard(self, tile: Tile) -> bool:
        """打牌"""
        if self.hand.remove_tile(tile):
            self.discards.append(tile)
            return True
        return False

    def can_chi(self, tile: Tile) -> List[List[Tile]]:
        """检查是否可以吃"""
        if not tile.is_number_tile:
            return []

        results = []
        counts = {}
        for t in self.hand.tiles:
            if t.suit == tile.suit:
                counts[t.value] = counts.get(t.value, 0) + 1

        v = tile.value
        if counts.get(v-2, 0) > 0 and counts.get(v-1, 0) > 0:
            results.append([Tile(tile.suit, v-2), Tile(tile.suit, v-1), tile])
        if counts.get(v-1, 0) > 0 and counts.get(v+1, 0) > 0:
            results.append([Tile(tile.suit, v-1), tile, Tile(tile.suit, v+1)])
        if counts.get(v+1, 0) > 0 and counts.get(v+2, 0) > 0:
            results.append([tile, Tile(tile.suit, v+1), Tile(tile.suit, v+2)])

        return results

    def can_pong(self, tile: Tile) -> bool:
        """检查是否可以碰"""
        count = sum(1 for t in self.hand.tiles if t == tile)
        return count >= 2

    def can_gang(self, tile: Tile) -> bool:
        """检查是否可以杠"""
        count = sum(1 for t in self.hand.tiles if t == tile)
        return count >= 3

    def can_an_gang(self) -> List[Tile]:
        """检查是否可以暗杠"""
        counts = {}
        for t in self.hand.tiles:
            counts[t] = counts.get(t, 0) + 1
        return [tile for tile, count in counts.items() if count >= 4]

    def can_hu(self, tile: Optional[Tile] = None) -> bool:
        """检查是否可以胡牌"""
        if tile:
            test_tiles = self.hand.tiles + [tile]
        else:
            test_tiles = self.hand.tiles
        temp_hand = Hand(test_tiles)
        temp_hand.melds = self.hand.melds
        return temp_hand.is_winning()

    def do_pong(self, tile: Tile, from_player: int):
        """执行碰操作"""
        removed = 0
        new_tiles = []
        for t in self.hand.tiles:
            if t == tile and removed < 2:
                removed += 1
            else:
                new_tiles.append(t)
        self.hand.tiles = new_tiles
        self.hand.melds.append(Meld("pong", [tile, tile, tile], from_player))

    def do_chi(self, tiles: List[Tile], tile: Tile, from_player: int):
        """执行吃操作"""
        for t in tiles:
            if t != tile:
                self.hand.remove_tile(t)
        self.hand.melds.append(Meld("chi", sorted(tiles), from_player))

    def do_gang(self, tile: Tile, from_player: int):
        """执行明杠操作"""
        removed = 0
        new_tiles = []
        for t in self.hand.tiles:
            if t == tile and removed < 3:
                removed += 1
            else:
                new_tiles.append(t)
        self.hand.tiles = new_tiles
        self.hand.melds.append(Meld("gang", [tile]*4, from_player))

    def do_an_gang(self, tile: Tile):
        """执行暗杠操作"""
        new_tiles = [t for t in self.hand.tiles if t != tile]
        self.hand.tiles = new_tiles
        self.hand.melds.append(Meld("an_gang", [tile]*4))

    def status(self) -> str:
        """玩家状态信息"""
        lines = [
            f"{'='*50}",
            f"玩家: {self.name} ({self.seat_wind_name}家) | 分数: {self.score}",
            f"{'='*50}",
            self.hand.display(),
            f"已打: {TileSet.tiles_to_str(self.discards[-8:]) if self.discards else '无'}",
            f"向听数: {self.hand.calculate_shanten()}",
        ]

        shanten = self.hand.calculate_shanten()
        if shanten == 0:
            waiting = self.hand.get_waiting_tiles()
            if waiting:
                lines.append(f"听牌: {TileSet.tiles_to_str(waiting)}")
        elif shanten == -1:
            lines.append("*** 已胡牌！***")

        return "\n".join(lines)
