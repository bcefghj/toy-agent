"""
生肖预测器
基于多维度统计分析的预测引擎
声明：预测结果仅供参考，开码结果完全随机
"""
import random
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from collections import Counter

from .zodiac_card import (
    ZodiacCard, ZODIAC_ORDER, ZODIAC_CLASH, ZODIAC_LIUHE, ZODIAC_SANHE,
    DOMESTIC, WILD, SKY_ZODIAC, EARTH_ZODIAC,
    RED_NUMBERS, BLUE_NUMBERS, GREEN_NUMBERS
)
from .draw_engine import DrawResult
from .analyzer import ZodiacAnalyzer


class ZodiacPredictor:
    """
    十二生肖49码预测器

    综合多种分析维度给出参考预测：
    1. 遗漏回补策略 - 长期未出的生肖概率回归
    2. 热门趋势策略 - 热门生肖惯性延续
    3. 对冲互补策略 - 基于对冲/六合/三合关系
    4. 波色平衡策略 - 红蓝绿波色轮转
    5. 综合加权策略 - 多维度综合评分
    """

    def __init__(self, card: ZodiacCard = None):
        self.card = card or ZodiacCard()
        self.analyzer = ZodiacAnalyzer(self.card)

    def _score_by_missing(self, history: List[DrawResult]) -> Dict[str, float]:
        """遗漏回补评分：遗漏期数越大，评分越高"""
        missing = self.analyzer.missing_analysis(history)
        if not missing:
            return {z: 1.0 for z in ZODIAC_ORDER}

        current = missing.get("当前遗漏", {})
        avg_interval = missing.get("平均间隔", {})

        scores = {}
        for z in ZODIAC_ORDER:
            cur = current.get(z, 0)
            avg = avg_interval.get(z, 12)
            # 当前遗漏超过平均间隔越多，评分越高
            ratio = cur / avg if avg > 0 else 0
            scores[z] = min(ratio * 10, 20)  # 封顶20分

        return scores

    def _score_by_frequency(self, history: List[DrawResult], window: int = 20) -> Dict[str, float]:
        """热门趋势评分：近期频率越高，评分越高"""
        recent = history[-window:] if len(history) >= window else history
        if not recent:
            return {z: 1.0 for z in ZODIAC_ORDER}

        counter = Counter(r.special_zodiac for r in recent)
        total = len(recent)

        scores = {}
        for z in ZODIAC_ORDER:
            freq = counter.get(z, 0) / total if total > 0 else 0
            scores[z] = freq * 60  # 频率乘以60

        return scores

    def _score_by_correlation(self, history: List[DrawResult]) -> Dict[str, float]:
        """关联关系评分：基于上一期的对冲/六合/三合关系"""
        if not history:
            return {z: 1.0 for z in ZODIAC_ORDER}

        last_zodiac = history[-1].special_zodiac
        scores = {z: 1.0 for z in ZODIAC_ORDER}

        # 对冲生肖加分
        clash = ZODIAC_CLASH.get(last_zodiac)
        if clash:
            scores[clash] += 3.0

        # 六合生肖加分
        liuhe = ZODIAC_LIUHE.get(last_zodiac)
        if liuhe:
            scores[liuhe] += 2.5

        # 三合生肖加分
        sanhe = ZODIAC_SANHE.get(last_zodiac, ())
        for s in sanhe:
            scores[s] += 2.0

        return scores

    def _score_by_color_balance(self, history: List[DrawResult], window: int = 15) -> Dict[str, float]:
        """波色平衡评分：偏离均衡越多的波色加分越高"""
        recent = history[-window:] if len(history) >= window else history
        if not recent:
            return {z: 1.0 for z in ZODIAC_ORDER}

        color_counter = Counter(r.special_color for r in recent)
        total = len(recent)
        expected = total / 3

        # 找出最冷的波色
        color_deficit = {}
        for color in ["红波", "蓝波", "绿波"]:
            actual = color_counter.get(color, 0)
            color_deficit[color] = expected - actual

        scores = {z: 1.0 for z in ZODIAC_ORDER}
        for z in ZODIAC_ORDER:
            nums = self.card.get_numbers_by_zodiac(z)
            for n in nums:
                color = self.card.get_number_info(n)["波色"]
                deficit = color_deficit.get(color, 0)
                if deficit > 0:
                    scores[z] += deficit * 0.5

        return scores

    def _score_by_odd_even_balance(self, history: List[DrawResult], window: int = 10) -> Dict[str, float]:
        """单双平衡评分"""
        recent = history[-window:] if len(history) >= window else history
        if not recent:
            return {z: 1.0 for z in ZODIAC_ORDER}

        odd_count = sum(1 for r in recent if r.special_number % 2 == 1)
        even_count = len(recent) - odd_count

        prefer_odd = even_count > odd_count
        scores = {z: 1.0 for z in ZODIAC_ORDER}
        for z in ZODIAC_ORDER:
            nums = self.card.get_numbers_by_zodiac(z)
            odd_nums = sum(1 for n in nums if n % 2 == 1)
            even_nums = len(nums) - odd_nums
            if prefer_odd:
                scores[z] += odd_nums * 0.5
            else:
                scores[z] += even_nums * 0.5

        return scores

    def predict(self, history: List[DrawResult],
                weights: Dict[str, float] = None) -> Dict:
        """
        综合预测

        weights: 各策略权重，默认:
            遗漏回补: 0.30
            热门趋势: 0.20
            关联关系: 0.20
            波色平衡: 0.15
            单双平衡: 0.15
        """
        default_weights = {
            "遗漏回补": 0.30,
            "热门趋势": 0.20,
            "关联关系": 0.20,
            "波色平衡": 0.15,
            "单双平衡": 0.15,
        }
        weights = weights or default_weights

        # 计算各维度评分
        scores_missing = self._score_by_missing(history)
        scores_freq = self._score_by_frequency(history)
        scores_corr = self._score_by_correlation(history)
        scores_color = self._score_by_color_balance(history)
        scores_odd_even = self._score_by_odd_even_balance(history)

        # 加权综合
        final_scores = {}
        for z in ZODIAC_ORDER:
            final_scores[z] = (
                scores_missing[z] * weights["遗漏回补"] +
                scores_freq[z] * weights["热门趋势"] +
                scores_corr[z] * weights["关联关系"] +
                scores_color[z] * weights["波色平衡"] +
                scores_odd_even[z] * weights["单双平衡"]
            )

        # 排序
        sorted_zodiacs = sorted(final_scores.items(), key=lambda x: x[1], reverse=True)

        # 推荐号码
        top_zodiacs = [z for z, _ in sorted_zodiacs[:4]]
        recommended_numbers = []
        for z in top_zodiacs:
            nums = self.card.get_numbers_by_zodiac(z)
            recommended_numbers.extend(nums)

        # 各维度详情
        dimension_details = {
            "遗漏回补": {z: round(scores_missing[z], 2) for z in ZODIAC_ORDER},
            "热门趋势": {z: round(scores_freq[z], 2) for z in ZODIAC_ORDER},
            "关联关系": {z: round(scores_corr[z], 2) for z in ZODIAC_ORDER},
            "波色平衡": {z: round(scores_color[z], 2) for z in ZODIAC_ORDER},
            "单双平衡": {z: round(scores_odd_even[z], 2) for z in ZODIAC_ORDER},
        }

        return {
            "预测日期": datetime.now().strftime("%Y-%m-%d"),
            "分析期数": len(history),
            "综合评分排名": sorted_zodiacs,
            "推荐生肖": top_zodiacs,
            "推荐号码": sorted(recommended_numbers),
            "各维度评分": dimension_details,
            "权重配置": weights,
            "上期信息": {
                "生肖": history[-1].special_zodiac if history else "无",
                "号码": history[-1].special_number if history else "无",
                "波色": history[-1].special_color if history else "无",
            } if history else {},
        }

    def format_prediction(self, prediction: Dict) -> str:
        """格式化预测结果输出"""
        lines = []
        lines.append("🔮" + "=" * 56 + "🔮")
        lines.append("      十二生肖49码 AI预测参考")
        lines.append("🔮" + "=" * 56 + "🔮")
        lines.append(f"\n📅 预测日期: {prediction['预测日期']}")
        lines.append(f"📊 分析数据: {prediction['分析期数']} 期历史数据\n")

        if prediction.get("上期信息"):
            info = prediction["上期信息"]
            lines.append(f"📋 上期回顾: 特码 {info.get('号码', '-')} "
                          f"({info.get('生肖', '-')}) {info.get('波色', '-')}")
            lines.append("")

        lines.append("─" * 58)
        lines.append("【综合评分排名】")
        lines.append(f"{'排名':<6}{'生肖':<8}{'综合分':<10}{'推荐度':<10}")
        lines.append("─" * 58)

        for i, (zodiac, score) in enumerate(prediction["综合评分排名"]):
            star = "⭐" * min(5, max(1, int(score / 2)))
            marker = " 🏆" if i < 4 else ""
            lines.append(f" {i + 1:<5}{zodiac:<8}{score:<10.2f}{star}{marker}")

        lines.append("")
        lines.append("─" * 58)
        lines.append("【推荐方案】")
        rec_zodiacs = prediction["推荐生肖"]
        lines.append(f"  🎯 推荐生肖(Top4): {' '.join(rec_zodiacs)}")

        for z in rec_zodiacs:
            nums = self.card.get_numbers_by_zodiac(z)
            nums_str = " ".join(f"{n:02d}" for n in nums)
            color = self.card.zodiac_info[z].wave_color
            lines.append(f"     {z}: {nums_str} ({color})")

        rec_nums = prediction["推荐号码"]
        lines.append(f"\n  📌 推荐号码池({len(rec_nums)}个): "
                      f"{' '.join(f'{n:02d}' for n in rec_nums)}")

        lines.append("")
        lines.append("─" * 58)
        lines.append("【各维度评分明细】")
        for dim_name, dim_scores in prediction["各维度评分"].items():
            top3 = sorted(dim_scores.items(), key=lambda x: x[1], reverse=True)[:3]
            top3_str = " > ".join(f"{z}({s})" for z, s in top3)
            weight = prediction["权重配置"].get(dim_name, 0)
            lines.append(f"  {dim_name}(权重{weight:.0%}): {top3_str}")

        lines.append("")
        lines.append("🔮" + "=" * 56 + "🔮")
        lines.append("⚠️  免责声明: 以上预测基于统计学方法，仅供参考和娱乐")
        lines.append("    开码结果完全随机，请勿据此进行任何形式的赌博投注")
        lines.append("🔮" + "=" * 56 + "🔮")

        return "\n".join(lines)

    def quick_predict(self, history: List[DrawResult]) -> str:
        """快速预测并返回格式化结果"""
        prediction = self.predict(history)
        return self.format_prediction(prediction)
