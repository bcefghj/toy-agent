"""
开码引擎
模拟每日开码过程，支持历史记录、统计等
"""
import random
import json
import os
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict

from .zodiac_card import ZodiacCard, ZODIAC_ORDER


@dataclass
class DrawResult:
    """单次开码结果"""
    date: str
    period: str  # 期号
    numbers: List[int]  # 开出的号码（正码+特码）
    special_number: int  # 特码
    special_zodiac: str  # 特码对应生肖
    special_color: str  # 特码波色
    timestamp: str

    def to_dict(self) -> Dict:
        return asdict(self)


class DrawEngine:
    """
    开码引擎
    模拟49码开码过程，每次开出7个号码（6正码+1特码）
    """

    def __init__(self, year: int = None, history_file: str = None):
        self.card = ZodiacCard(year)
        self.history: List[DrawResult] = []
        self.history_file = history_file or os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "draw_history.json"
        )
        self._load_history()

    def _load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.history = [DrawResult(**item) for item in data]
            except (json.JSONDecodeError, TypeError):
                self.history = []

    def _save_history(self):
        os.makedirs(os.path.dirname(self.history_file), exist_ok=True)
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump([r.to_dict() for r in self.history], f, ensure_ascii=False, indent=2)

    def _generate_period(self, date: datetime) -> str:
        """生成期号: 年份+三位序号"""
        year = date.year
        day_of_year = date.timetuple().tm_yday
        return f"{year}{day_of_year:03d}"

    def draw(self, date: datetime = None, seed: int = None) -> DrawResult:
        """
        执行一次开码
        从1-49中随机抽取7个不重复号码，最后一个为特码
        """
        date = date or datetime.now()
        if seed is not None:
            random.seed(seed)
        else:
            random.seed(int(date.strftime("%Y%m%d%H%M%S")) + random.randint(0, 9999))

        all_numbers = list(range(1, 50))
        drawn = random.sample(all_numbers, 7)

        regular_numbers = sorted(drawn[:6])
        special_number = drawn[6]

        special_zodiac = self.card.get_zodiac_by_number(special_number)
        special_info = self.card.get_number_info(special_number)

        result = DrawResult(
            date=date.strftime("%Y-%m-%d"),
            period=self._generate_period(date),
            numbers=regular_numbers + [special_number],
            special_number=special_number,
            special_zodiac=special_zodiac,
            special_color=special_info["波色"],
            timestamp=datetime.now().isoformat(),
        )

        self.history.append(result)
        self._save_history()
        return result

    def draw_multiple(self, count: int, start_date: datetime = None) -> List[DrawResult]:
        """连续开码多期"""
        start_date = start_date or datetime.now()
        results = []
        for i in range(count):
            date = start_date + timedelta(days=i)
            result = self.draw(date=date)
            results.append(result)
        return results

    def get_history(self, last_n: int = None) -> List[DrawResult]:
        if last_n:
            return self.history[-last_n:]
        return self.history

    def get_statistics(self) -> Dict:
        """统计历史开码数据"""
        if not self.history:
            return {"message": "暂无历史数据"}

        stats = {
            "总期数": len(self.history),
            "生肖出现次数": {z: 0 for z in ZODIAC_ORDER},
            "波色统计": {"红波": 0, "蓝波": 0, "绿波": 0},
            "号码出现次数": {i: 0 for i in range(1, 50)},
            "单双统计": {"单": 0, "双": 0},
            "大小统计": {"大": 0, "小": 0},
            "生肖连续未出现期数": {z: 0 for z in ZODIAC_ORDER},
        }

        for result in self.history:
            stats["生肖出现次数"][result.special_zodiac] += 1
            stats["波色统计"][result.special_color] += 1
            sn = result.special_number
            stats["号码出现次数"][sn] += 1
            stats["单双统计"]["单" if sn % 2 == 1 else "双"] += 1
            stats["大小统计"]["大" if sn >= 25 else "小"] += 1

        # 计算遗漏值
        for zodiac in ZODIAC_ORDER:
            count = 0
            for result in reversed(self.history):
                if result.special_zodiac == zodiac:
                    break
                count += 1
            stats["生肖连续未出现期数"][zodiac] = count

        # 计算热门和冷门
        zodiac_counts = stats["生肖出现次数"]
        sorted_zodiacs = sorted(zodiac_counts.items(), key=lambda x: x[1], reverse=True)
        stats["热门生肖"] = [z for z, _ in sorted_zodiacs[:3]]
        stats["冷门生肖"] = [z for z, _ in sorted_zodiacs[-3:]]

        num_counts = stats["号码出现次数"]
        sorted_nums = sorted(num_counts.items(), key=lambda x: x[1], reverse=True)
        stats["热门号码"] = [n for n, _ in sorted_nums[:5] if _ > 0]
        stats["冷门号码"] = [n for n, c in sorted_nums[-5:] if c == 0] or [n for n, _ in sorted_nums[-5:]]

        return stats

    def format_result(self, result: DrawResult) -> str:
        """格式化输出开码结果"""
        lines = []
        lines.append("┌" + "─" * 50 + "┐")
        lines.append(f"│ 📅 日期: {result.date}  期号: {result.period}")
        lines.append("├" + "─" * 50 + "┤")

        regular = result.numbers[:6]
        regular_str = "  ".join(f"{n:02d}" for n in regular)
        lines.append(f"│ 正码: {regular_str}")
        lines.append(f"│ 特码: {result.special_number:02d}  "
                      f"生肖: {result.special_zodiac}  "
                      f"波色: {result.special_color}")
        lines.append("├" + "─" * 50 + "┤")

        info = self.card.get_number_info(result.special_number)
        lines.append(f"│ 特码属性: {info['家野']} | {info['天地']} | "
                      f"{info['阴阳']} | {info['单双']} | {info['大小']}")
        lines.append(f"│ 五行: {info['五行']}  合数: {info['合数']}")
        lines.append(f"│ 对冲: {info['对冲生肖']}  "
                      f"六合: {info['六合生肖']}  "
                      f"三合: {'、'.join(info['三合生肖'])}")
        lines.append("└" + "─" * 50 + "┘")

        return "\n".join(lines)
