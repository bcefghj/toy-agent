"""
生肖数据分析器
对历史开码数据进行多维度统计分析
"""
from typing import Dict, List, Tuple, Optional
from collections import Counter, defaultdict
from datetime import datetime

from .zodiac_card import (
    ZodiacCard, ZODIAC_ORDER, ZODIAC_CLASH, ZODIAC_LIUHE, ZODIAC_SANHE,
    RED_NUMBERS, BLUE_NUMBERS, GREEN_NUMBERS, DOMESTIC, WILD,
    SKY_ZODIAC, EARTH_ZODIAC
)
from .draw_engine import DrawResult


class ZodiacAnalyzer:
    """
    多维度生肖数据分析器
    提供遗漏分析、频率分析、走势分析、关联分析等
    """

    def __init__(self, card: ZodiacCard = None):
        self.card = card or ZodiacCard()

    def frequency_analysis(self, history: List[DrawResult]) -> Dict:
        """频率分析：统计各生肖/号码出现频率"""
        if not history:
            return {}

        total = len(history)
        zodiac_counter = Counter()
        number_counter = Counter()
        color_counter = Counter()

        for r in history:
            zodiac_counter[r.special_zodiac] += 1
            number_counter[r.special_number] += 1
            color_counter[r.special_color] += 1

        # 理论频率：12生肖各 1/12 ≈ 8.33%
        zodiac_freq = {}
        for z in ZODIAC_ORDER:
            count = zodiac_counter.get(z, 0)
            freq = count / total * 100 if total > 0 else 0
            deviation = freq - (100 / 12)
            zodiac_freq[z] = {
                "次数": count,
                "频率": round(freq, 2),
                "偏差": round(deviation, 2),
                "状态": "偏热" if deviation > 2 else ("偏冷" if deviation < -2 else "正常"),
            }

        return {
            "总期数": total,
            "生肖频率": zodiac_freq,
            "号码频率": dict(number_counter.most_common()),
            "波色频率": dict(color_counter),
        }

    def missing_analysis(self, history: List[DrawResult]) -> Dict:
        """遗漏分析：计算各生肖当前遗漏期数和历史最大遗漏"""
        if not history:
            return {}

        current_missing = {z: 0 for z in ZODIAC_ORDER}
        max_missing = {z: 0 for z in ZODIAC_ORDER}
        temp_missing = {z: 0 for z in ZODIAC_ORDER}

        for r in history:
            for z in ZODIAC_ORDER:
                if z == r.special_zodiac:
                    if temp_missing[z] > max_missing[z]:
                        max_missing[z] = temp_missing[z]
                    temp_missing[z] = 0
                else:
                    temp_missing[z] += 1

        # 当前遗漏 = 从最后一期往前数
        for z in ZODIAC_ORDER:
            current_missing[z] = temp_missing[z]
            if temp_missing[z] > max_missing[z]:
                max_missing[z] = temp_missing[z]

        avg_interval = {}
        for z in ZODIAC_ORDER:
            count = sum(1 for r in history if r.special_zodiac == z)
            avg_interval[z] = round(len(history) / count, 2) if count > 0 else len(history)

        return {
            "当前遗漏": current_missing,
            "历史最大遗漏": max_missing,
            "平均间隔": avg_interval,
        }

    def trend_analysis(self, history: List[DrawResult], window: int = 10) -> Dict:
        """走势分析：分析近期走势和趋势"""
        if len(history) < window:
            window = len(history)
        if not history:
            return {}

        recent = history[-window:]
        older = history[:-window] if len(history) > window else []

        recent_zodiacs = [r.special_zodiac for r in recent]
        recent_numbers = [r.special_number for r in recent]
        recent_colors = [r.special_color for r in recent]

        # 近期生肖连续性分析
        consecutive = {}
        for z in ZODIAC_ORDER:
            max_streak = 0
            current_streak = 0
            for rz in recent_zodiacs:
                if rz == z:
                    current_streak += 1
                    max_streak = max(max_streak, current_streak)
                else:
                    current_streak = 0
            consecutive[z] = max_streak

        # 号码区间分析
        zones = {"小(01-16)": 0, "中(17-33)": 0, "大(34-49)": 0}
        for n in recent_numbers:
            if n <= 16:
                zones["小(01-16)"] += 1
            elif n <= 33:
                zones["中(17-33)"] += 1
            else:
                zones["大(34-49)"] += 1

        # 单双走势
        odd_even = {"单": sum(1 for n in recent_numbers if n % 2 == 1),
                     "双": sum(1 for n in recent_numbers if n % 2 == 0)}

        # 家野走势
        domestic_wild = {
            "家禽": sum(1 for z in recent_zodiacs if z in DOMESTIC),
            "野兽": sum(1 for z in recent_zodiacs if z in WILD),
        }

        # 波色走势
        color_trend = Counter(recent_colors)

        return {
            "分析窗口": window,
            "近期特码序列": recent_numbers,
            "近期生肖序列": recent_zodiacs,
            "生肖连开记录": {k: v for k, v in consecutive.items() if v > 0},
            "号码区间分布": zones,
            "单双分布": odd_even,
            "家野分布": domestic_wild,
            "波色走势": dict(color_trend),
        }

    def correlation_analysis(self, history: List[DrawResult]) -> Dict:
        """关联分析：分析生肖之间的关联规律"""
        if len(history) < 2:
            return {}

        # 分析相邻两期的生肖关系
        follow_counter = defaultdict(Counter)
        clash_follow = 0
        liuhe_follow = 0
        sanhe_follow = 0

        for i in range(1, len(history)):
            prev_z = history[i - 1].special_zodiac
            curr_z = history[i].special_zodiac
            follow_counter[prev_z][curr_z] += 1

            if ZODIAC_CLASH.get(prev_z) == curr_z:
                clash_follow += 1
            if ZODIAC_LIUHE.get(prev_z) == curr_z:
                liuhe_follow += 1
            if curr_z in ZODIAC_SANHE.get(prev_z, ()):
                sanhe_follow += 1

        total_transitions = len(history) - 1
        return {
            "对冲后开对冲比例": round(clash_follow / total_transitions * 100, 2) if total_transitions else 0,
            "六合后开六合比例": round(liuhe_follow / total_transitions * 100, 2) if total_transitions else 0,
            "三合后开三合比例": round(sanhe_follow / total_transitions * 100, 2) if total_transitions else 0,
            "转移概率矩阵(top3)": {
                z: dict(counter.most_common(3))
                for z, counter in follow_counter.items()
            },
        }

    def comprehensive_report(self, history: List[DrawResult]) -> str:
        """生成综合分析报告"""
        freq = self.frequency_analysis(history)
        missing = self.missing_analysis(history)
        trend = self.trend_analysis(history)
        corr = self.correlation_analysis(history)

        lines = []
        lines.append("=" * 60)
        lines.append("      📊 十二生肖49码 综合分析报告")
        lines.append("=" * 60)
        lines.append(f"\n📈 数据量: {freq.get('总期数', 0)} 期\n")

        # 频率分析
        lines.append("─" * 60)
        lines.append("【一、生肖频率分析】")
        lines.append(f"{'生肖':<6}{'次数':<8}{'频率%':<10}{'偏差%':<10}{'状态':<6}")
        for z in ZODIAC_ORDER:
            zf = freq.get("生肖频率", {}).get(z, {})
            lines.append(
                f"{z:<6}{zf.get('次数', 0):<8}"
                f"{zf.get('频率', 0):<10}{zf.get('偏差', 0):<10}"
                f"{zf.get('状态', '-'):<6}"
            )

        # 遗漏分析
        lines.append("\n" + "─" * 60)
        lines.append("【二、遗漏值分析】")
        lines.append(f"{'生肖':<6}{'当前遗漏':<10}{'最大遗漏':<10}{'平均间隔':<10}")
        m = missing
        for z in ZODIAC_ORDER:
            lines.append(
                f"{z:<6}{m.get('当前遗漏', {}).get(z, 0):<10}"
                f"{m.get('历史最大遗漏', {}).get(z, 0):<10}"
                f"{m.get('平均间隔', {}).get(z, 0):<10}"
            )

        # 走势
        if trend:
            lines.append("\n" + "─" * 60)
            lines.append("【三、近期走势分析】")
            lines.append(f"  分析窗口: 近 {trend.get('分析窗口', 0)} 期")
            lines.append(f"  号码区间: {trend.get('号码区间分布', {})}")
            lines.append(f"  单双分布: {trend.get('单双分布', {})}")
            lines.append(f"  家野分布: {trend.get('家野分布', {})}")
            lines.append(f"  波色走势: {trend.get('波色走势', {})}")
            if trend.get("生肖连开记录"):
                lines.append(f"  连开记录: {trend['生肖连开记录']}")

        # 关联
        if corr:
            lines.append("\n" + "─" * 60)
            lines.append("【四、关联分析】")
            lines.append(f"  对冲跟开比例: {corr.get('对冲后开对冲比例', 0)}%")
            lines.append(f"  六合跟开比例: {corr.get('六合后开六合比例', 0)}%")
            lines.append(f"  三合跟开比例: {corr.get('三合后开三合比例', 0)}%")

        lines.append("\n" + "=" * 60)
        lines.append("⚠️  声明: 以上分析仅基于数学统计，开码结果完全随机")
        lines.append("    不构成任何投注建议，请理性对待")
        lines.append("=" * 60)

        return "\n".join(lines)
