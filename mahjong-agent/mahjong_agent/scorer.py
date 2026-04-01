"""
国标麻将计分模块
实现81种番种中的主要番种识别与计分
"""

from typing import List, Dict, Tuple, Optional, Set
from mahjong_agent.tiles import Tile, TileSuit, TileSet, WIND_NAMES, DRAGON_NAMES
from mahjong_agent.hand import Hand, Meld
import copy


class WinDecomposition:
    """胡牌拆解结果"""

    def __init__(self):
        self.melds: List[List[Tile]] = []  # 四组面子
        self.pair: List[Tile] = []          # 雀头
        self.is_seven_pairs = False
        self.is_thirteen_orphans = False


class FanResult:
    """番种结果"""

    def __init__(self, name: str, fan: int, description: str = ""):
        self.name = name
        self.fan = fan
        self.description = description

    def __repr__(self):
        return f"{self.name}({self.fan}番)"


class MahjongScorer:
    """国标麻将番种计算器"""

    def __init__(self):
        self.seat_wind = 1  # 门风（1=东 2=南 3=西 4=北）
        self.round_wind = 1  # 圈风
        self.is_self_draw = False  # 自摸
        self.is_last_tile = False  # 海底/河底
        self.is_kong_draw = False  # 杠上开花
        self.is_rob_kong = False   # 抢杠和

    def decompose_hand(self, hand: Hand) -> List[WinDecomposition]:
        """将胡牌拆解为所有可能的面子+雀头组合"""
        results = []

        counts = {}
        for t in hand.tiles:
            counts[t.id] = counts.get(t.id, 0) + 1

        if len(hand.tiles) == 14 and hand.melds == []:
            orphan_ids = [1, 9, 11, 19, 21, 29, 31, 32, 33, 34, 41, 42, 43]
            if all(counts.get(oid, 0) >= 1 for oid in orphan_ids):
                dec = WinDecomposition()
                dec.is_thirteen_orphans = True
                results.append(dec)

            pair_count = sum(1 for c in counts.values() if c >= 2)
            distinct = len(counts)
            if distinct == 7 and pair_count == 7 and len(hand.tiles) == 14:
                dec = WinDecomposition()
                dec.is_seven_pairs = True
                dec.pair = list(hand.tiles)
                results.append(dec)

        self._decompose_recursive(counts, hand.melds, [], None, results)
        return results

    def _id_to_tile(self, tid: int) -> Optional[Tile]:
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

    def _decompose_recursive(self, counts: Dict[int, int], fixed_melds: List[Meld],
                              melds: List[List[Tile]], pair: Optional[List[Tile]],
                              results: List[WinDecomposition]):
        total = sum(counts.values())
        needed_melds = 4 - len(fixed_melds)

        if total == 0 and len(melds) == needed_melds and pair is not None:
            dec = WinDecomposition()
            dec.melds = [m.tiles for m in fixed_melds] + melds
            dec.pair = pair
            results.append(dec)
            return

        if total <= 0:
            return

        ids_with_tiles = sorted(tid for tid, c in counts.items() if c > 0)
        if not ids_with_tiles:
            return
        first = ids_with_tiles[0]

        if pair is None and counts[first] >= 2:
            counts[first] -= 2
            tile = self._id_to_tile(first)
            self._decompose_recursive(counts, fixed_melds, melds, [tile, tile], results)
            counts[first] += 2

        if len(melds) < needed_melds:
            if counts[first] >= 3:
                tile = self._id_to_tile(first)
                counts[first] -= 3
                self._decompose_recursive(counts, fixed_melds, melds + [[tile, tile, tile]], pair, results)
                counts[first] += 3

            tile = self._id_to_tile(first)
            if tile and tile.is_number_tile and tile.value <= 7:
                n1, n2 = first + 1, first + 2
                if counts.get(n1, 0) > 0 and counts.get(n2, 0) > 0:
                    t1 = self._id_to_tile(n1)
                    t2 = self._id_to_tile(n2)
                    counts[first] -= 1
                    counts[n1] -= 1
                    counts[n2] -= 1
                    self._decompose_recursive(counts, fixed_melds, melds + [[tile, t1, t2]], pair, results)
                    counts[first] += 1
                    counts[n1] += 1
                    counts[n2] += 1

    def calculate_fan(self, hand: Hand, win_tile: Optional[Tile] = None) -> Tuple[int, List[FanResult]]:
        """
        计算番数
        返回: (总番数, 番种列表)
        """
        decompositions = self.decompose_hand(hand)
        if not decompositions:
            return 0, []

        best_fan = 0
        best_results = []

        for dec in decompositions:
            fans = self._evaluate_decomposition(hand, dec, win_tile)
            total = sum(f.fan for f in fans)
            if total > best_fan:
                best_fan = total
                best_results = fans

        return best_fan, best_results

    def _evaluate_decomposition(self, hand: Hand, dec: WinDecomposition,
                                 win_tile: Optional[Tile]) -> List[FanResult]:
        fans = []

        if dec.is_thirteen_orphans:
            fans.append(FanResult("十三幺", 88, "集齐13种幺九牌加一对"))
            return fans

        if dec.is_seven_pairs:
            fans.append(FanResult("七对", 24, "7个不同的对子"))
            tiles = hand.tiles
            suits = set(t.suit for t in tiles)
            if len(suits) == 1 and list(suits)[0] in (TileSuit.WAN, TileSuit.BING, TileSuit.TIAO):
                fans.append(FanResult("清一色", 24))
            if all(t.is_honor_tile for t in tiles):
                fans.append(FanResult("字一色", 64))
            self._check_common_fans(hand, fans)
            return fans

        all_melds = dec.melds
        pair = dec.pair

        self._check_88_fans(all_melds, pair, hand, fans)
        self._check_64_fans(all_melds, pair, hand, fans)
        self._check_48_fans(all_melds, pair, hand, fans)
        self._check_32_fans(all_melds, pair, hand, fans)
        self._check_24_fans(all_melds, pair, hand, fans)
        self._check_16_fans(all_melds, pair, hand, fans)
        self._check_12_fans(all_melds, pair, hand, fans)
        self._check_8_fans(all_melds, pair, hand, fans)
        self._check_low_fans(all_melds, pair, hand, fans)
        self._check_common_fans(hand, fans)

        if not fans:
            fans.append(FanResult("无番和", 8, "和牌但无番种，计8分"))

        return fans

    def _is_sequence(self, meld: List[Tile]) -> bool:
        if len(meld) != 3:
            return False
        if not all(t.is_number_tile for t in meld):
            return False
        vals = sorted(t.value for t in meld)
        suits = set(t.suit for t in meld)
        return len(suits) == 1 and vals[2] - vals[0] == 2 and vals[1] - vals[0] == 1

    def _is_triplet(self, meld: List[Tile]) -> bool:
        if len(meld) < 3:
            return False
        return all(t == meld[0] for t in meld)

    def _all_tiles(self, melds: List[List[Tile]], pair: List[Tile]) -> List[Tile]:
        tiles = []
        for m in melds:
            tiles.extend(m)
        tiles.extend(pair)
        return tiles

    def _check_88_fans(self, melds, pair, hand, fans):
        all_tiles = self._all_tiles(melds, pair)

        wind_counts = {}
        for t in all_tiles:
            if t.suit == TileSuit.FENG:
                wind_counts[t.value] = wind_counts.get(t.value, 0) + 1
        triplet_winds = [w for w, c in wind_counts.items() if c >= 3]
        if len(triplet_winds) == 4:
            fans.append(FanResult("大四喜", 88, "四种风牌各一刻"))

        dragon_counts = {}
        for t in all_tiles:
            if t.suit == TileSuit.JIAN:
                dragon_counts[t.value] = dragon_counts.get(t.value, 0) + 1
        triplet_dragons = [d for d, c in dragon_counts.items() if c >= 3]
        if len(triplet_dragons) == 3:
            fans.append(FanResult("大三元", 88, "中发白各一刻"))

        green_tiles = {
            Tile(TileSuit.TIAO, 2), Tile(TileSuit.TIAO, 3),
            Tile(TileSuit.TIAO, 4), Tile(TileSuit.TIAO, 6),
            Tile(TileSuit.TIAO, 8), Tile(TileSuit.JIAN, 2)
        }
        if all(any(t == gt for gt in green_tiles) for t in all_tiles):
            fans.append(FanResult("绿一色", 88, "全部由绿色牌组成"))

        suits = set(t.suit for t in all_tiles)
        if len(suits) == 1 and TileSuit.WAN in suits:
            vals = sorted(t.value for t in all_tiles)
            if vals == [1, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 9] or \
               vals == [1, 1, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9]:
                fans.append(FanResult("九莲宝灯", 88, "1112345678999同花色"))

    def _check_64_fans(self, melds, pair, hand, fans):
        all_tiles = self._all_tiles(melds, pair)

        if all(t.is_terminal_or_honor for t in all_tiles) and \
           all(t.is_terminal for t in all_tiles if t.is_number_tile) and \
           not any(t.is_honor_tile for t in all_tiles):
            fans.append(FanResult("清幺九", 64, "全部由1和9组成"))

        wind_counts = {}
        for t in all_tiles:
            if t.suit == TileSuit.FENG:
                wind_counts[t.value] = wind_counts.get(t.value, 0) + 1
        triplet_winds = [w for w, c in wind_counts.items() if c >= 3]
        pair_winds = [w for w, c in wind_counts.items() if c == 2]
        if len(triplet_winds) == 3 and len(pair_winds) >= 1:
            if not any(f.name == "大四喜" for f in fans):
                fans.append(FanResult("小四喜", 64, "三种风牌刻子加一种风牌雀头"))

        dragon_counts = {}
        for t in all_tiles:
            if t.suit == TileSuit.JIAN:
                dragon_counts[t.value] = dragon_counts.get(t.value, 0) + 1
        triplet_dragons = [d for d, c in dragon_counts.items() if c >= 3]
        pair_dragons = [d for d, c in dragon_counts.items() if c == 2]
        if len(triplet_dragons) == 2 and len(pair_dragons) >= 1:
            if not any(f.name == "大三元" for f in fans):
                fans.append(FanResult("小三元", 64, "中发白两刻一对"))

        if all(t.is_honor_tile for t in all_tiles):
            fans.append(FanResult("字一色", 64, "全部由字牌组成"))

        triplets = [m for m in melds if self._is_triplet(m)]
        concealed_triplets = [m for m in triplets if not any(
            mm.meld_type in ("pong", "gang") and set(tt.id for tt in mm.tiles) == set(tt.id for tt in m)
            for mm in hand.melds
        )]
        if len(concealed_triplets) >= 4:
            fans.append(FanResult("四暗刻", 64, "四个暗刻"))

    def _check_48_fans(self, melds, pair, hand, fans):
        sequences = [m for m in melds if self._is_sequence(m)]
        for i in range(len(sequences)):
            same_count = sum(1 for j in range(len(sequences))
                           if sorted(t.id for t in sequences[i]) == sorted(t.id for t in sequences[j]))
            if same_count >= 4:
                fans.append(FanResult("一色四同顺", 48, "同花色同数字四组顺子"))
                break

    def _check_32_fans(self, melds, pair, hand, fans):
        gang_count = sum(1 for m in hand.melds if m.meld_type in ("gang", "an_gang"))
        if gang_count >= 3:
            fans.append(FanResult("三杠", 32, "三个杠"))

        all_tiles = self._all_tiles(melds, pair)
        if all(t.is_terminal_or_honor for t in all_tiles):
            if not any(f.name in ("清幺九",) for f in fans):
                fans.append(FanResult("混幺九", 32, "全部由幺九和字牌组成"))

    def _check_24_fans(self, melds, pair, hand, fans):
        all_tiles = self._all_tiles(melds, pair)
        suits = set(t.suit for t in all_tiles if t.is_number_tile)
        has_honor = any(t.is_honor_tile for t in all_tiles)

        if len(suits) == 1 and not has_honor:
            fans.append(FanResult("清一色", 24, "全部同一花色数牌"))

        if all(not t.is_honor_tile for t in all_tiles):
            vals = [t.value for t in all_tiles if t.is_number_tile]
            if all(v >= 6 for v in vals):
                fans.append(FanResult("全大", 24, "全部由6-9的数牌组成"))
            if all(4 <= v <= 6 for v in vals):
                fans.append(FanResult("全中", 24, "全部由4-6的数牌组成"))
            if all(v <= 4 for v in vals):
                fans.append(FanResult("全小", 24, "全部由1-4的数牌组成"))

        sequences = [m for m in melds if self._is_sequence(m)]
        for i in range(len(sequences)):
            same_count = sum(1 for j in range(len(sequences))
                           if sorted(t.id for t in sequences[i]) == sorted(t.id for t in sequences[j]))
            if same_count >= 3:
                fans.append(FanResult("一色三同顺", 24, "同花色同数字三组顺子"))
                break

        triplets = [m for m in melds if self._is_triplet(m)]
        if len(triplets) >= 3:
            vals = sorted(triplets[0][0].value for _ in range(3))

    def _check_16_fans(self, melds, pair, hand, fans):
        sequences = [m for m in melds if self._is_sequence(m)]
        for seq in sequences:
            vals = sorted(t.value for t in seq)
            suit = seq[0].suit
            if vals == [1, 2, 3]:
                has_456 = any(sorted(t.value for t in s) == [4, 5, 6] and s[0].suit == suit for s in sequences)
                has_789 = any(sorted(t.value for t in s) == [7, 8, 9] and s[0].suit == suit for s in sequences)
                if has_456 and has_789:
                    fans.append(FanResult("清龙", 16, "同花色123+456+789"))
                    break

        triplets = [m for m in melds if self._is_triplet(m)]
        concealed = sum(1 for m in triplets if not any(
            mm.meld_type in ("pong", "gang") for mm in hand.melds
        ))
        if concealed >= 3 or len(triplets) >= 3:
            if len(triplets) >= 3:
                fans.append(FanResult("三暗刻", 16, "三个暗刻"))

        all_tiles = self._all_tiles(melds, pair)
        if all(t.value == 5 for t in all_tiles if t.is_number_tile):
            fans.append(FanResult("全带五", 16, "每组都含有5"))

    def _check_12_fans(self, melds, pair, hand, fans):
        all_tiles = self._all_tiles(melds, pair)
        vals = [t.value for t in all_tiles if t.is_number_tile]
        if vals and all(v >= 6 for v in vals):
            if not any(f.name == "全大" for f in fans):
                fans.append(FanResult("大于五", 12, "数牌全部大于5"))
        if vals and all(v <= 4 for v in vals):
            if not any(f.name == "全小" for f in fans):
                fans.append(FanResult("小于五", 12, "数牌全部小于5"))

        wind_triplets = sum(1 for m in melds if self._is_triplet(m) and m[0].suit == TileSuit.FENG)
        if wind_triplets >= 3:
            fans.append(FanResult("三风刻", 12, "三个风牌刻子"))

    def _check_8_fans(self, melds, pair, hand, fans):
        all_tiles = self._all_tiles(melds, pair)
        suits = set(t.suit for t in all_tiles if t.is_number_tile)
        has_honor = any(t.is_honor_tile for t in all_tiles)

        if len(suits) == 1 and has_honor:
            fans.append(FanResult("混一色", 8, "一种花色数牌加字牌"))

        num_suits = set()
        for t in all_tiles:
            if t.is_number_tile:
                num_suits.add(t.suit)
        has_feng = any(t.suit == TileSuit.FENG for t in all_tiles)
        has_jian = any(t.suit == TileSuit.JIAN for t in all_tiles)
        if len(num_suits) == 3 and has_feng and has_jian:
            fans.append(FanResult("五门齐", 6))

        triplets = [m for m in melds if self._is_triplet(m)]
        if len(triplets) == 4:
            fans.append(FanResult("碰碰和", 6, "四组刻子加雀头"))

        sequences = sorted(
            [m for m in melds if self._is_sequence(m)],
            key=lambda m: (m[0].suit.value, min(t.value for t in m))
        )
        if len(sequences) >= 3:
            for i in range(len(sequences) - 2):
                s1, s2, s3 = sequences[i], sequences[i+1], sequences[i+2]
                suits = {s1[0].suit, s2[0].suit, s3[0].suit}
                v1, v2, v3 = min(t.value for t in s1), min(t.value for t in s2), min(t.value for t in s3)
                if len(suits) == 3 and v1 == v2 == v3:
                    fans.append(FanResult("三色三同顺", 8, "三种花色相同数字顺子"))
                    break

    def _check_low_fans(self, melds, pair, hand, fans):
        all_tiles = self._all_tiles(melds, pair)

        if all(not t.is_terminal_or_honor for t in all_tiles):
            fans.append(FanResult("断幺九", 2, "没有幺九和字牌"))

        for m in melds:
            if self._is_triplet(m) and m[0].suit == TileSuit.FENG:
                if m[0].value == self.seat_wind:
                    fans.append(FanResult("门风刻", 2, f"{WIND_NAMES[self.seat_wind]}风刻"))
                if m[0].value == self.round_wind:
                    fans.append(FanResult("圈风刻", 2, f"{WIND_NAMES[self.round_wind]}风圈"))
            if self._is_triplet(m) and m[0].suit == TileSuit.JIAN:
                fans.append(FanResult("箭刻", 2, f"{DRAGON_NAMES[m[0].value]}刻"))

        if not hand.melds:
            fans.append(FanResult("门前清", 2, "没有吃碰杠"))

        if all(t.is_number_tile for t in all_tiles):
            fans.append(FanResult("无字", 1))

        sequences = [m for m in melds if self._is_sequence(m)]
        for i in range(len(sequences)):
            for j in range(i+1, len(sequences)):
                if sorted(t.id for t in sequences[i]) == sorted(t.id for t in sequences[j]):
                    fans.append(FanResult("一般高", 1, "同花色两组相同顺子"))
                    break

        for i in range(len(sequences)):
            for j in range(i+1, len(sequences)):
                s_i = set(t.suit for t in sequences[i])
                s_j = set(t.suit for t in sequences[j])
                v_i = sorted(t.value for t in sequences[i])
                v_j = sorted(t.value for t in sequences[j])
                if s_i != s_j and v_i == v_j:
                    fans.append(FanResult("喜相逢", 1, "不同花色两组相同数字顺子"))
                    break

        if pair[0].suit == TileSuit.JIAN:
            fans.append(FanResult("箭对", 1, f"{DRAGON_NAMES[pair[0].value]}对"))

    def _check_common_fans(self, hand, fans):
        if self.is_self_draw:
            fans.append(FanResult("自摸", 1))
        if len(hand.flowers) > 0:
            fans.append(FanResult("花牌", len(hand.flowers), f"{len(hand.flowers)}张花牌"))
