"""
十二生肖49码生肖卡
包含生肖与号码的映射、波色、五行、属性等完整数据
"""
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ZodiacInfo:
    """单个生肖的完整信息"""
    name: str
    numbers: List[int]
    wave_color: str  # 红/蓝/绿
    element: str  # 五行
    yin_yang: str  # 阴阳
    category: str  # 家禽/野兽
    sky_earth: str  # 天肖/地肖
    gender: str  # 男肖/女肖
    season: str  # 对应季节
    direction: str  # 对应方位


# 十二生肖排序（固定顺序）
ZODIAC_ORDER = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]

# 年份对应的生肖起始（天干地支60年一循环）
YEAR_ZODIAC_MAP = {
    0: "猴", 1: "鸡", 2: "狗", 3: "猪", 4: "鼠", 5: "牛",
    6: "虎", 7: "兔", 8: "龙", 9: "蛇", 10: "马", 11: "羊"
}

# 波色固定分配（不随年份变化）
RED_NUMBERS = [1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46]
BLUE_NUMBERS = [3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48]
GREEN_NUMBERS = [5, 6, 11, 16, 17, 21, 22, 27, 28, 32, 33, 38, 39, 43, 44, 49]

# 五行分配（2026年）
ELEMENTS_2026 = {
    "金": [3, 4, 11, 12, 25, 26, 33, 34, 41, 42],
    "木": [7, 8, 15, 16, 23, 24, 37, 38, 45, 46],
    "水": [13, 14, 21, 22, 29, 30, 43, 44],
    "火": [1, 2, 9, 10, 17, 18, 31, 32, 39, 40, 47, 48],
    "土": [5, 6, 19, 20, 27, 28, 35, 36, 49],
}

# 生肖属性
DOMESTIC = {"牛", "马", "羊", "鸡", "狗", "猪"}  # 家禽
WILD = {"鼠", "虎", "兔", "龙", "蛇", "猴"}  # 野兽
SKY_ZODIAC = {"龙", "兔", "牛", "马", "猴", "猪"}  # 天肖
EARTH_ZODIAC = {"鼠", "虎", "蛇", "羊", "鸡", "狗"}  # 地肖
MALE_ZODIAC = {"鼠", "牛", "虎", "龙", "马", "猴", "狗"}  # 男肖
FEMALE_ZODIAC = {"兔", "蛇", "羊", "鸡", "猪"}  # 女肖

# 生肖对应季节和方位
ZODIAC_SEASON = {
    "鼠": "冬", "牛": "冬", "虎": "春", "兔": "春",
    "龙": "春", "蛇": "夏", "马": "夏", "羊": "夏",
    "猴": "秋", "鸡": "秋", "狗": "秋", "猪": "冬"
}
ZODIAC_DIRECTION = {
    "鼠": "北", "牛": "东北", "虎": "东北", "兔": "东",
    "龙": "东南", "蛇": "东南", "马": "南", "羊": "西南",
    "猴": "西南", "鸡": "西", "狗": "西北", "猪": "西北"
}

# 生肖对冲关系
ZODIAC_CLASH = {
    "鼠": "马", "马": "鼠", "牛": "羊", "羊": "牛",
    "虎": "猴", "猴": "虎", "兔": "鸡", "鸡": "兔",
    "龙": "狗", "狗": "龙", "蛇": "猪", "猪": "蛇"
}

# 生肖六合关系
ZODIAC_LIUHE = {
    "鼠": "牛", "牛": "鼠", "虎": "猪", "猪": "虎",
    "兔": "狗", "狗": "兔", "龙": "鸡", "鸡": "龙",
    "蛇": "猴", "猴": "蛇", "马": "羊", "羊": "马"
}

# 生肖三合关系
ZODIAC_SANHE = {
    "鼠": ("龙", "猴"), "牛": ("蛇", "鸡"), "虎": ("马", "狗"),
    "兔": ("羊", "猪"), "龙": ("鼠", "猴"), "蛇": ("牛", "鸡"),
    "马": ("虎", "狗"), "羊": ("兔", "猪"), "猴": ("鼠", "龙"),
    "鸡": ("牛", "蛇"), "狗": ("虎", "马"), "猪": ("兔", "羊")
}


class ZodiacCard:
    """
    十二生肖49码生肖卡
    根据年份自动计算生肖与号码的对应关系
    """

    def __init__(self, year: int = None):
        self.year = year or datetime.now().year
        self.zodiac_numbers = self._calculate_zodiac_numbers()
        self.zodiac_info = self._build_zodiac_info()

    def _get_year_zodiac(self) -> str:
        """获取当年的生肖"""
        return YEAR_ZODIAC_MAP[self.year % 12]

    def _calculate_zodiac_numbers(self) -> Dict[str, List[int]]:
        """
        根据年份计算每个生肖对应的号码
        规则：当年生肖排第一位（对应01号），然后按地支逆序排列
        """
        year_zodiac = self._get_year_zodiac()
        year_idx = ZODIAC_ORDER.index(year_zodiac)

        zodiac_numbers = {}
        for num in range(1, 50):
            offset = (num - 1) % 12
            zodiac_idx = (year_idx - offset) % 12
            zodiac = ZODIAC_ORDER[zodiac_idx]
            if zodiac not in zodiac_numbers:
                zodiac_numbers[zodiac] = []
            zodiac_numbers[zodiac].append(num)

        return zodiac_numbers

    def _get_wave_color(self, number: int) -> str:
        if number in RED_NUMBERS:
            return "红波"
        elif number in BLUE_NUMBERS:
            return "蓝波"
        elif number in GREEN_NUMBERS:
            return "绿波"
        return "未知"

    def _get_element(self, number: int) -> str:
        for element, numbers in ELEMENTS_2026.items():
            if number in numbers:
                return element
        return "未知"

    def _get_zodiac_main_color(self, zodiac: str) -> str:
        """获取生肖的主波色（取其号码中出现最多的波色）"""
        numbers = self.zodiac_numbers.get(zodiac, [])
        colors = {"红波": 0, "蓝波": 0, "绿波": 0}
        for n in numbers:
            c = self._get_wave_color(n)
            if c in colors:
                colors[c] += 1
        return max(colors, key=colors.get)

    def _build_zodiac_info(self) -> Dict[str, ZodiacInfo]:
        info = {}
        for zodiac in ZODIAC_ORDER:
            numbers = self.zodiac_numbers.get(zodiac, [])
            info[zodiac] = ZodiacInfo(
                name=zodiac,
                numbers=numbers,
                wave_color=self._get_zodiac_main_color(zodiac),
                element="混合",
                yin_yang="阳" if ZODIAC_ORDER.index(zodiac) % 2 == 0 else "阴",
                category="家禽" if zodiac in DOMESTIC else "野兽",
                sky_earth="天肖" if zodiac in SKY_ZODIAC else "地肖",
                gender="男肖" if zodiac in MALE_ZODIAC else "女肖",
                season=ZODIAC_SEASON[zodiac],
                direction=ZODIAC_DIRECTION[zodiac],
            )
        return info

    def get_number_info(self, number: int) -> Dict:
        """查询某个号码的完整信息"""
        if number < 1 or number > 49:
            raise ValueError(f"号码必须在1-49之间，收到: {number}")

        zodiac = self.get_zodiac_by_number(number)
        return {
            "号码": f"{number:02d}",
            "生肖": zodiac,
            "波色": self._get_wave_color(number),
            "五行": self._get_element(number),
            "家野": "家禽" if zodiac in DOMESTIC else "野兽",
            "天地": "天肖" if zodiac in SKY_ZODIAC else "地肖",
            "阴阳": "阳" if ZODIAC_ORDER.index(zodiac) % 2 == 0 else "阴",
            "单双": "单" if number % 2 == 1 else "双",
            "大小": "大" if number >= 25 else "小",
            "合数": (number // 10 + number % 10),
            "对冲生肖": ZODIAC_CLASH.get(zodiac, ""),
            "六合生肖": ZODIAC_LIUHE.get(zodiac, ""),
            "三合生肖": ZODIAC_SANHE.get(zodiac, ("", "")),
        }

    def get_zodiac_by_number(self, number: int) -> str:
        for zodiac, nums in self.zodiac_numbers.items():
            if number in nums:
                return zodiac
        return "未知"

    def get_numbers_by_zodiac(self, zodiac: str) -> List[int]:
        return self.zodiac_numbers.get(zodiac, [])

    def get_numbers_by_color(self, color: str) -> List[int]:
        color_map = {"红": RED_NUMBERS, "蓝": BLUE_NUMBERS, "绿": GREEN_NUMBERS}
        for key, nums in color_map.items():
            if key in color:
                return nums
        return []

    def display_card(self) -> str:
        """生成美观的生肖卡显示"""
        year_zodiac = self._get_year_zodiac()
        lines = []
        lines.append("=" * 70)
        lines.append(f"  🐲 {self.year}年 十二生肖49码对照卡 ({year_zodiac}年) 🐲")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"{'生肖':<6}{'号码':<30}{'波色':<8}{'属性':<8}{'天地':<6}")
        lines.append("-" * 70)

        for zodiac in ZODIAC_ORDER:
            info = self.zodiac_info[zodiac]
            nums_str = " ".join(f"{n:02d}" for n in info.numbers)
            lines.append(
                f"{zodiac:<6}{nums_str:<30}{info.wave_color:<8}"
                f"{info.category:<8}{info.sky_earth:<6}"
            )

        lines.append("-" * 70)
        lines.append("")
        lines.append("【波色分布】")
        lines.append(f"  🔴 红波: {' '.join(f'{n:02d}' for n in RED_NUMBERS)}")
        lines.append(f"  🔵 蓝波: {' '.join(f'{n:02d}' for n in BLUE_NUMBERS)}")
        lines.append(f"  🟢 绿波: {' '.join(f'{n:02d}' for n in GREEN_NUMBERS)}")
        lines.append("")
        lines.append("【生肖属性】")
        lines.append(f"  家禽: {' '.join(sorted(DOMESTIC))}")
        lines.append(f"  野兽: {' '.join(sorted(WILD))}")
        lines.append(f"  天肖: {' '.join(sorted(SKY_ZODIAC))}")
        lines.append(f"  地肖: {' '.join(sorted(EARTH_ZODIAC))}")
        lines.append("")
        lines.append("【对冲关系】")
        shown = set()
        for z1, z2 in ZODIAC_CLASH.items():
            pair = tuple(sorted([z1, z2]))
            if pair not in shown:
                lines.append(f"  {z1} ↔ {z2}")
                shown.add(pair)
        lines.append("")
        lines.append("=" * 70)

        return "\n".join(lines)

    def __repr__(self):
        return f"ZodiacCard(year={self.year}, zodiac={self._get_year_zodiac()}年)"
