"""
🐲 十二生肖49码 Agent 完整实战演示
==================================
演示内容：
1. 生肖卡展示
2. 模拟50期开码
3. 综合统计分析
4. AI预测下期
5. 验证预测（模拟开码验证）
"""
import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.zodiac_card import ZodiacCard, ZODIAC_ORDER
from core.draw_engine import DrawEngine
from core.analyzer import ZodiacAnalyzer
from core.predictor import ZodiacPredictor


def separator(title: str):
    print(f"\n{'🐲' * 3} {title} {'🐲' * 3}")
    print("=" * 60)


def main():
    year = 2026
    print("🐲" * 28)
    print("      十二生肖49码 Agent v1.0 - 完整实战演示")
    print(f"      演示时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"      设定年份: {year}年 (马年)")
    print("🐲" * 28)

    # ===== 第一部分：生肖卡 =====
    separator("第一部分：2026年生肖卡")
    card = ZodiacCard(year)
    print(card.display_card())

    # 查询示例
    print("\n📍 查询示例 - 号码01的详细信息:")
    info = card.get_number_info(1)
    for k, v in info.items():
        if isinstance(v, tuple):
            v = "、".join(v)
        print(f"  {k}: {v}")

    print("\n📍 查询示例 - 生肖【龙】的号码:")
    dragon_nums = card.get_numbers_by_zodiac("龙")
    print(f"  龙: {' '.join(f'{n:02d}' for n in dragon_nums)}")

    # ===== 第二部分：模拟开码 =====
    separator("第二部分：模拟50期开码")

    # 清理旧数据，使用全新引擎
    history_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "data", "demo_history.json")
    engine = DrawEngine(year, history_file=history_file)
    engine.history = []

    print("\n正在模拟50期开码...\n")
    start_date = datetime(2026, 3, 1)
    results = []
    for i in range(50):
        date = start_date + timedelta(days=i)
        result = engine.draw(date=date, seed=20260331 + i)
        results.append(result)

    # 显示前10期
    print(f"{'期号':<12}{'日期':<14}{'正码':<30}{'特码':<6}{'生肖':<6}{'波色':<6}")
    print("-" * 75)
    for r in results[:10]:
        regular = " ".join(f"{n:02d}" for n in r.numbers[:6])
        print(f"{r.period:<12}{r.date:<14}{regular:<30}"
              f"{r.special_number:02d}    {r.special_zodiac:<6}{r.special_color:<6}")
    print(f"... (共{len(results)}期，仅显示前10期)")

    # 显示最后5期
    print(f"\n最近5期:")
    print(f"{'期号':<12}{'日期':<14}{'特码':<6}{'生肖':<6}{'波色':<6}")
    print("-" * 50)
    for r in results[-5:]:
        print(f"{r.period:<12}{r.date:<14}{r.special_number:02d}    "
              f"{r.special_zodiac:<6}{r.special_color:<6}")

    # ===== 第三部分：综合分析 =====
    separator("第三部分：综合数据分析")
    analyzer = ZodiacAnalyzer(card)
    report = analyzer.comprehensive_report(results)
    print(report)

    # ===== 第四部分：AI预测 =====
    separator("第四部分：AI智能预测")
    predictor = ZodiacPredictor(card)
    prediction = predictor.predict(results)
    print(predictor.format_prediction(prediction))

    # ===== 第五部分：验证预测 =====
    separator("第五部分：预测验证（模拟开码验证）")

    recommended_zodiacs = prediction["推荐生肖"]
    recommended_numbers = prediction["推荐号码"]

    print(f"\n预测推荐生肖: {' '.join(recommended_zodiacs)}")
    print(f"预测推荐号码池: {' '.join(f'{n:02d}' for n in recommended_numbers)}")
    print("\n现在模拟开码5期来验证...\n")

    verify_results = []
    hit_zodiac = 0
    hit_number = 0

    for i in range(5):
        date = start_date + timedelta(days=50 + i)
        vr = engine.draw(date=date, seed=99999 + i * 7)
        verify_results.append(vr)

        zodiac_hit = "✅" if vr.special_zodiac in recommended_zodiacs else "❌"
        number_hit = "✅" if vr.special_number in recommended_numbers else "❌"

        if vr.special_zodiac in recommended_zodiacs:
            hit_zodiac += 1
        if vr.special_number in recommended_numbers:
            hit_number += 1

        print(f"  第{i + 1}期: 特码{vr.special_number:02d}({vr.special_zodiac}) "
              f"生肖命中{zodiac_hit} 号码命中{number_hit}")

    print(f"\n📊 验证结果:")
    print(f"  生肖命中率: {hit_zodiac}/5 = {hit_zodiac / 5 * 100:.0f}%")
    print(f"  号码命中率: {hit_number}/5 = {hit_number / 5 * 100:.0f}%")
    print(f"  (理论随机生肖命中率: 4/12 ≈ 33.3%)")
    print(f"  (理论随机号码命中率: ~{len(recommended_numbers)}/49 ≈ "
          f"{len(recommended_numbers) / 49 * 100:.1f}%)")

    # ===== 总结 =====
    separator("演示总结")
    print("""
    ✅ 生肖卡系统: 完整的2026年十二生肖49码对照表
    ✅ 开码引擎:   支持模拟开码、历史记录、JSON持久化
    ✅ 数据分析:   频率分析、遗漏分析、走势分析、关联分析
    ✅ AI预测:     五维度加权预测模型
    ✅ 实战验证:   模拟开码验证预测效果

    ⚠️  重要声明:
    本Agent仅用于学习和研究十二生肖文化及数据分析方法
    所有预测基于统计学原理，开码结果完全随机
    不构成任何投注建议，请勿用于赌博
    """)
    print("🐲" * 28)


if __name__ == "__main__":
    main()
