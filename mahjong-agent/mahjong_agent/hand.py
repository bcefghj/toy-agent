"""
手牌分析模块
胡牌检测、向听数计算、牌效率分析
"""

from typing import List, Optional, Dict, Tuple, Set
from mahjong_agent.tiles import Tile, TileSuit, TileSet
import copy


class Meld:
    """副露（吃/碰/杠）"""

    def __init__(self, meld_type: str, tiles: List[Tile], from_player: int = -1):
        self.meld_type = meld_type  # "chi" / "pong" / "gang" / "an_gang"
        self.tiles = tiles
        self.from_player = from_player

    def __repr__(self):
        type_name = {"chi": "吃", "pong": "碰", "gang": "明杠", "an_gang": "暗杠"}
        return f"[{type_name.get(self.meld_type, self.meld_type)}:{' '.join(str(t) for t in self.tiles)}]"


# 将 tile id 转换为 34 编码 (0-33)
# 万:0-8  饼:9-17  条:18-26  风:27-30  箭:31-33
def _tid_to_idx(tid: int) -> int:
    if 1 <= tid <= 9:
        return tid - 1
    elif 11 <= tid <= 19:
        return tid - 11 + 9
    elif 21 <= tid <= 29:
        return tid - 21 + 18
    elif 31 <= tid <= 34:
        return tid - 31 + 27
    elif 41 <= tid <= 43:
        return tid - 41 + 31
    return -1


def _idx_to_tid(idx: int) -> int:
    if 0 <= idx <= 8:
        return idx + 1
    elif 9 <= idx <= 17:
        return idx - 9 + 11
    elif 18 <= idx <= 26:
        return idx - 18 + 21
    elif 27 <= idx <= 30:
        return idx - 27 + 31
    elif 31 <= idx <= 33:
        return idx - 31 + 41
    return -1


def _id_to_tile(tid: int) -> Optional[Tile]:
    if 1 <= tid <= 9:
        return Tile(TileSuit.WAN, tid)
    elif 11 <= tid <= 19:
        return Tile(TileSuit.BING, tid - 10)
    elif 21 <= tid <= 29:
        return Tile(TileSuit.TIAO, tid - 20)
    elif 31 <= tid <= 34:
        return Tile(TileSuit.FENG, tid - 30)
    elif 41 <= tid <= 43:
        return Tile(TileSuit.JIAN, tid - 40)
    return None


ALL_TILE_IDS = (
    list(range(1, 10)) +            # 万
    list(range(11, 20)) +            # 饼
    list(range(21, 30)) +            # 条
    list(range(31, 35)) +            # 风
    list(range(41, 44))              # 箭
)


def _tiles_to_34(tiles: List[Tile]) -> List[int]:
    """将牌列表转为34长度的计数数组"""
    arr = [0] * 34
    for t in tiles:
        idx = _tid_to_idx(t.id)
        if idx >= 0:
            arr[idx] += 1
    return arr


def _check_win_34(arr: List[int], melds_count: int = 0) -> bool:
    """使用34编码检查胡牌"""
    needed = 4 - melds_count
    return _win_recursive(arr, needed, False)


def _win_recursive(arr: List[int], melds_needed: int, has_pair: bool) -> bool:
    if melds_needed == 0:
        if has_pair:
            return sum(arr) == 0
        for i in range(34):
            if arr[i] >= 2:
                arr[i] -= 2
                if sum(arr) == 0:
                    arr[i] += 2
                    return True
                arr[i] += 2
        return False

    idx = -1
    for i in range(34):
        if arr[i] > 0:
            idx = i
            break
    if idx < 0:
        return False

    if not has_pair and arr[idx] >= 2:
        arr[idx] -= 2
        if _win_recursive(arr, melds_needed, True):
            arr[idx] += 2
            return True
        arr[idx] += 2

    if arr[idx] >= 3:
        arr[idx] -= 3
        if _win_recursive(arr, melds_needed - 1, has_pair):
            arr[idx] += 3
            return True
        arr[idx] += 3

    if idx < 27 and idx % 9 <= 6:
        if arr[idx] > 0 and arr[idx+1] > 0 and arr[idx+2] > 0:
            arr[idx] -= 1
            arr[idx+1] -= 1
            arr[idx+2] -= 1
            if _win_recursive(arr, melds_needed - 1, has_pair):
                arr[idx] += 1
                arr[idx+1] += 1
                arr[idx+2] += 1
                return True
            arr[idx] += 1
            arr[idx+1] += 1
            arr[idx+2] += 1

    return False


def _shanten_normal_34(arr: List[int], melds_fixed: int) -> int:
    """高效向听数计算（标准型）"""
    best = [8]
    needed = 4 - melds_fixed
    _shanten_normal_rec(arr, 0, 0, 0, 0, needed, best)
    return best[0]


def _shanten_normal_rec(arr, pos, mentsu, tatsu, jantai, needed, best):
    """
    pos: 当前处理到的位置 (0-33)
    mentsu: 完成的面子数
    tatsu: 搭子数
    jantai: 是否有雀头 (0 or 1)
    """
    cur = 8 - 2 * mentsu - tatsu - jantai
    if cur < best[0]:
        best[0] = cur

    if mentsu + tatsu >= needed:
        return
    if best[0] <= -1:
        return

    while pos < 34 and arr[pos] == 0:
        pos += 1

    if pos >= 34:
        return

    # 刻子
    if arr[pos] >= 3:
        arr[pos] -= 3
        _shanten_normal_rec(arr, pos, mentsu + 1, tatsu, jantai, needed, best)
        arr[pos] += 3

    # 顺子 (仅数牌)
    if pos < 27 and pos % 9 <= 6 and arr[pos+1] > 0 and arr[pos+2] > 0:
        arr[pos] -= 1
        arr[pos+1] -= 1
        arr[pos+2] -= 1
        _shanten_normal_rec(arr, pos, mentsu + 1, tatsu, jantai, needed, best)
        arr[pos] += 1
        arr[pos+1] += 1
        arr[pos+2] += 1

    # 雀头
    if arr[pos] >= 2 and jantai == 0:
        arr[pos] -= 2
        _shanten_normal_rec(arr, pos, mentsu, tatsu, 1, needed, best)
        arr[pos] += 2

    # 对子搭子
    if arr[pos] >= 2:
        arr[pos] -= 2
        _shanten_normal_rec(arr, pos, mentsu, tatsu + 1, jantai, needed, best)
        arr[pos] += 2

    # 两面/边张搭子
    if pos < 27 and pos % 9 <= 7 and arr[pos+1] > 0:
        arr[pos] -= 1
        arr[pos+1] -= 1
        _shanten_normal_rec(arr, pos, mentsu, tatsu + 1, jantai, needed, best)
        arr[pos] += 1
        arr[pos+1] += 1

    # 嵌张搭子
    if pos < 27 and pos % 9 <= 6 and arr[pos+2] > 0:
        arr[pos] -= 1
        arr[pos+2] -= 1
        _shanten_normal_rec(arr, pos, mentsu, tatsu + 1, jantai, needed, best)
        arr[pos] += 1
        arr[pos+2] += 1

    # 跳过当前牌
    n = arr[pos]
    arr[pos] = 0
    _shanten_normal_rec(arr, pos + 1, mentsu, tatsu, jantai, needed, best)
    arr[pos] = n


def _shanten_seven_pairs_34(arr: List[int]) -> int:
    pairs = sum(1 for x in arr if x >= 2)
    kinds = sum(1 for x in arr if x >= 1)
    return 6 - pairs + max(0, 7 - kinds)


def _shanten_thirteen_34(arr: List[int]) -> int:
    orphan_idx = [0, 8, 9, 17, 18, 26, 27, 28, 29, 30, 31, 32, 33]
    found = sum(1 for i in orphan_idx if arr[i] > 0)
    has_pair = any(arr[i] >= 2 for i in orphan_idx)
    return 13 - found - (1 if has_pair else 0)


class Hand:
    """手牌管理与分析"""

    def __init__(self, tiles: Optional[List[Tile]] = None):
        self.tiles: List[Tile] = tiles or []
        self.melds: List[Meld] = []
        self.flowers: List[Tile] = []

    @property
    def free_tiles(self) -> List[Tile]:
        return self.tiles

    @property
    def total_tiles(self) -> int:
        return len(self.tiles) + sum(len(m.tiles) for m in self.melds)

    def add_tile(self, tile: Tile):
        self.tiles.append(tile)

    def remove_tile(self, tile: Tile) -> bool:
        for i, t in enumerate(self.tiles):
            if t == tile:
                self.tiles.pop(i)
                return True
        return False

    def sort(self):
        self.tiles.sort()

    def is_winning(self, tiles: Optional[List[Tile]] = None) -> bool:
        check_tiles = tiles or self.tiles
        arr = _tiles_to_34(check_tiles)

        if _check_win_34(arr, len(self.melds)):
            return True

        if len(self.melds) == 0 and sum(arr) == 14:
            orphan_idx = [0, 8, 9, 17, 18, 26, 27, 28, 29, 30, 31, 32, 33]
            if all(arr[i] >= 1 for i in orphan_idx):
                return True

            pairs = sum(1 for x in arr if x == 2)
            kinds = sum(1 for x in arr if x >= 1)
            if kinds == 7 and pairs == 7:
                return True

        return False

    def calculate_shanten(self, tiles: Optional[List[Tile]] = None) -> int:
        check_tiles = tiles or self.tiles
        arr = _tiles_to_34(check_tiles)

        if _check_win_34(list(arr), len(self.melds)):
            return -1

        best = _shanten_normal_34(list(arr), len(self.melds))

        if len(self.melds) == 0:
            best = min(best, _shanten_seven_pairs_34(arr))
            best = min(best, _shanten_thirteen_34(arr))

        return best

    def get_waiting_tiles(self) -> List[Tile]:
        if self.calculate_shanten() != 0:
            return []

        waiting = []
        for tid in ALL_TILE_IDS:
            tile = _id_to_tile(tid)
            if tile:
                test_tiles = self.tiles + [tile]
                if self.is_winning(test_tiles):
                    waiting.append(tile)
        return waiting

    def get_discard_candidates(self) -> List[Tuple[Tile, int, List[Tile]]]:
        """
        获取每张手牌打出后的向听数和进张
        返回: [(打出的牌, 向听数, 进张列表), ...]
        """
        results = []
        seen = set()
        for tile in self.tiles:
            if tile.id in seen:
                continue
            seen.add(tile.id)

            new_tiles = []
            found = False
            for t in self.tiles:
                if t == tile and not found:
                    found = True
                    continue
                new_tiles.append(t)

            temp_hand = Hand(new_tiles)
            temp_hand.melds = self.melds
            shanten = temp_hand.calculate_shanten()

            useful_tiles = []
            if shanten >= 0:
                tile_counts = _tiles_to_34(new_tiles)
                for tid in ALL_TILE_IDS:
                    idx = _tid_to_idx(tid)
                    if tile_counts[idx] >= 4:
                        continue
                    t = _id_to_tile(tid)
                    if t:
                        test = new_tiles + [t]
                        temp2 = Hand(test)
                        temp2.melds = self.melds
                        if temp2.calculate_shanten() < shanten:
                            useful_tiles.append(t)

            results.append((tile, shanten, useful_tiles))

        results.sort(key=lambda x: (x[1], -len(x[2])))
        return results

    def display(self) -> str:
        self.sort()
        parts = []
        if self.melds:
            parts.append("副露: " + " ".join(str(m) for m in self.melds))
        parts.append("手牌: " + TileSet.tiles_to_str(self.tiles))
        parts.append("图形: " + TileSet.tiles_to_emoji(self.tiles))
        if self.flowers:
            parts.append("花牌: " + " ".join(str(f) for f in self.flowers))
        return "\n".join(parts)
