"""
麻将牌定义模块
支持国标麻将的全部144张牌：万、饼、条、风、箭、花
"""

from enum import Enum, IntEnum
from typing import List, Optional, Dict, Tuple
import random
import copy


class TileSuit(Enum):
    WAN = "万"      # 万子
    BING = "饼"     # 饼子（筒子）
    TIAO = "条"     # 条子（索子）
    FENG = "风"     # 风牌
    JIAN = "箭"     # 箭牌（中发白）
    HUA = "花"      # 花牌


class WindType(IntEnum):
    EAST = 1    # 东
    SOUTH = 2   # 南
    WEST = 3    # 西
    NORTH = 4   # 北


class DragonType(IntEnum):
    ZHONG = 1   # 中
    FA = 2      # 发
    BAI = 3     # 白


WIND_NAMES = {1: "东", 2: "南", 3: "西", 4: "北"}
DRAGON_NAMES = {1: "中", 2: "发", 3: "白"}
FLOWER_NAMES = {1: "梅", 2: "兰", 3: "竹", 4: "菊", 5: "春", 6: "夏", 7: "秋", 8: "冬"}


class Tile:
    """单张麻将牌"""

    def __init__(self, suit: TileSuit, value: int):
        self.suit = suit
        self.value = value

    @property
    def is_number_tile(self) -> bool:
        return self.suit in (TileSuit.WAN, TileSuit.BING, TileSuit.TIAO)

    @property
    def is_honor_tile(self) -> bool:
        return self.suit in (TileSuit.FENG, TileSuit.JIAN)

    @property
    def is_terminal(self) -> bool:
        return self.is_number_tile and self.value in (1, 9)

    @property
    def is_terminal_or_honor(self) -> bool:
        return self.is_terminal or self.is_honor_tile

    @property
    def id(self) -> int:
        """唯一标识，用于内部编码"""
        if self.suit == TileSuit.WAN:
            return self.value
        elif self.suit == TileSuit.BING:
            return 10 + self.value
        elif self.suit == TileSuit.TIAO:
            return 20 + self.value
        elif self.suit == TileSuit.FENG:
            return 30 + self.value
        elif self.suit == TileSuit.JIAN:
            return 40 + self.value
        else:
            return 50 + self.value

    def __repr__(self):
        if self.suit == TileSuit.FENG:
            return f"{WIND_NAMES[self.value]}风"
        elif self.suit == TileSuit.JIAN:
            return f"{DRAGON_NAMES[self.value]}"
        elif self.suit == TileSuit.HUA:
            return f"{FLOWER_NAMES.get(self.value, str(self.value))}花"
        else:
            return f"{self.value}{self.suit.value}"

    def __eq__(self, other):
        if not isinstance(other, Tile):
            return False
        return self.suit == other.suit and self.value == other.value

    def __hash__(self):
        return hash((self.suit, self.value))

    def __lt__(self, other):
        return self.id < other.id

    def to_emoji(self) -> str:
        """返回牌的emoji/unicode表示"""
        suit_symbols = {
            TileSuit.WAN: ["🀇", "🀈", "🀉", "🀊", "🀋", "🀌", "🀍", "🀎", "🀏"],
            TileSuit.BING: ["🀙", "🀚", "🀛", "🀜", "🀝", "🀞", "🀟", "🀠", "🀡"],
            TileSuit.TIAO: ["🀐", "🀑", "🀒", "🀓", "🀔", "🀕", "🀖", "🀗", "🀘"],
            TileSuit.FENG: ["🀀", "🀁", "🀂", "🀃"],
            TileSuit.JIAN: ["🀄", "🀅", "🀆"],
        }
        if self.suit == TileSuit.HUA:
            return "🌸"
        symbols = suit_symbols.get(self.suit, [])
        idx = self.value - 1
        if 0 <= idx < len(symbols):
            return symbols[idx]
        return "🀫"


class TileSet:
    """完整的一副麻将牌（144张）"""

    @staticmethod
    def create_full_set() -> List[Tile]:
        """创建完整的144张国标麻将牌"""
        tiles = []
        for suit in [TileSuit.WAN, TileSuit.BING, TileSuit.TIAO]:
            for value in range(1, 10):
                for _ in range(4):
                    tiles.append(Tile(suit, value))

        for value in range(1, 5):
            for _ in range(4):
                tiles.append(Tile(TileSuit.FENG, value))

        for value in range(1, 4):
            for _ in range(4):
                tiles.append(Tile(TileSuit.JIAN, value))

        for value in range(1, 9):
            tiles.append(Tile(TileSuit.HUA, value))

        return tiles

    @staticmethod
    def create_shuffled_set() -> List[Tile]:
        tiles = TileSet.create_full_set()
        random.shuffle(tiles)
        return tiles

    @staticmethod
    def tiles_to_str(tiles: List[Tile]) -> str:
        """将牌列表转为可读字符串"""
        sorted_tiles = sorted(tiles)
        return " ".join(str(t) for t in sorted_tiles)

    @staticmethod
    def tiles_to_emoji(tiles: List[Tile]) -> str:
        sorted_tiles = sorted(tiles)
        return " ".join(t.to_emoji() for t in sorted_tiles)

    @staticmethod
    def count_tiles(tiles: List[Tile]) -> Dict[Tile, int]:
        counts = {}
        for t in tiles:
            counts[t] = counts.get(t, 0) + 1
        return counts

    @staticmethod
    def tile_from_str(s: str) -> Optional[Tile]:
        """从字符串解析牌，如 '1万', '东风', '中'"""
        s = s.strip()
        if s.endswith("万"):
            return Tile(TileSuit.WAN, int(s[0]))
        elif s.endswith("饼"):
            return Tile(TileSuit.BING, int(s[0]))
        elif s.endswith("条"):
            return Tile(TileSuit.TIAO, int(s[0]))
        elif s in ("东风", "东"):
            return Tile(TileSuit.FENG, 1)
        elif s in ("南风", "南"):
            return Tile(TileSuit.FENG, 2)
        elif s in ("西风", "西"):
            return Tile(TileSuit.FENG, 3)
        elif s in ("北风", "北"):
            return Tile(TileSuit.FENG, 4)
        elif s == "中":
            return Tile(TileSuit.JIAN, 1)
        elif s == "发":
            return Tile(TileSuit.JIAN, 2)
        elif s == "白":
            return Tile(TileSuit.JIAN, 3)
        return None
