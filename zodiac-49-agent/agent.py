"""
十二生肖49码 Agent - 主交互系统
提供命令行交互界面，集成生肖卡、开码、分析、预测功能
"""
import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.zodiac_card import ZodiacCard, ZODIAC_ORDER
from core.draw_engine import DrawEngine
from core.analyzer import ZodiacAnalyzer
from core.predictor import ZodiacPredictor


class ZodiacAgent:
    """
    十二生肖49码 Agent
    集成生肖卡查询、模拟开码、数据分析、智能预测
    """

    def __init__(self, year: int = None):
        self.year = year or datetime.now().year
        self.card = ZodiacCard(self.year)
        self.engine = DrawEngine(self.year)
        self.analyzer = ZodiacAnalyzer(self.card)
        self.predictor = ZodiacPredictor(self.card)

    def show_card(self) -> str:
        """显示生肖卡"""
        return self.card.display_card()

    def query_number(self, number: int) -> str:
        """查询号码信息"""
        try:
            info = self.card.get_number_info(number)
            lines = [f"\n📍 号码 {number:02d} 详细信息:"]
            for k, v in info.items():
                if isinstance(v, tuple):
                    v = "、".join(v)
                lines.append(f"  {k}: {v}")
            return "\n".join(lines)
        except ValueError as e:
            return str(e)

    def query_zodiac(self, zodiac: str) -> str:
        """查询生肖信息"""
        if zodiac not in ZODIAC_ORDER:
            return f"未知生肖: {zodiac}，有效生肖: {'、'.join(ZODIAC_ORDER)}"

        info = self.card.zodiac_info[zodiac]
        nums_str = " ".join(f"{n:02d}" for n in info.numbers)
        lines = [
            f"\n🐾 生肖【{zodiac}】详细信息:",
            f"  对应号码: {nums_str}",
            f"  主波色: {info.wave_color}",
            f"  属性: {info.category} | {info.sky_earth} | {info.gender}",
            f"  阴阳: {info.yin_yang}",
            f"  季节: {info.season}",
            f"  方位: {info.direction}",
        ]
        return "\n".join(lines)

    def simulate_draw(self, count: int = 1) -> str:
        """模拟开码"""
        results = []
        for i in range(count):
            date = datetime.now() + timedelta(days=i)
            result = self.engine.draw(date=date)
            results.append(self.engine.format_result(result))

        return "\n\n".join(results)

    def show_history(self, last_n: int = 10) -> str:
        """显示历史开码记录"""
        history = self.engine.get_history(last_n)
        if not history:
            return "暂无历史记录"

        lines = [f"\n📜 最近 {len(history)} 期开码记录:\n"]
        lines.append(f"{'期号':<12}{'日期':<14}{'特码':<8}{'生肖':<6}{'波色':<8}")
        lines.append("-" * 50)
        for r in history:
            lines.append(
                f"{r.period:<12}{r.date:<14}{r.special_number:02d}    "
                f"{r.special_zodiac:<6}{r.special_color:<8}"
            )
        return "\n".join(lines)

    def show_statistics(self) -> str:
        """显示统计信息"""
        stats = self.engine.get_statistics()
        if "message" in stats:
            return stats["message"]

        lines = ["\n📊 历史数据统计:\n"]
        lines.append(f"总期数: {stats['总期数']}")
        lines.append(f"\n热门生肖: {'、'.join(stats['热门生肖'])}")
        lines.append(f"冷门生肖: {'、'.join(stats['冷门生肖'])}")
        lines.append(f"\n波色统计: 红波{stats['波色统计']['红波']}次 "
                      f"蓝波{stats['波色统计']['蓝波']}次 "
                      f"绿波{stats['波色统计']['绿波']}次")
        lines.append(f"单双统计: 单{stats['单双统计']['单']}次 "
                      f"双{stats['单双统计']['双']}次")
        lines.append(f"大小统计: 大{stats['大小统计']['大']}次 "
                      f"小{stats['大小统计']['小']}次")

        lines.append(f"\n生肖遗漏值:")
        for z in ZODIAC_ORDER:
            miss = stats["生肖连续未出现期数"][z]
            bar = "▓" * miss + "░" * (20 - miss)
            lines.append(f"  {z}: [{bar}] {miss}期")

        return "\n".join(lines)

    def analyze(self) -> str:
        """综合分析"""
        history = self.engine.get_history()
        if not history:
            return "暂无历史数据，请先模拟开码生成数据"
        return self.analyzer.comprehensive_report(history)

    def predict(self) -> str:
        """智能预测"""
        history = self.engine.get_history()
        if not history:
            return "暂无历史数据，请先模拟开码生成数据"
        return self.predictor.quick_predict(history)

    def run_interactive(self):
        """运行交互式命令行界面"""
        print("\n" + "🐲" * 25)
        print("  欢迎使用 十二生肖49码 Agent v1.0")
        print(f"  当前年份: {self.year}年 ({self.card._get_year_zodiac()}年)")
        print("🐲" * 25)
        print("""
可用命令:
  card        - 查看生肖卡
  number <N>  - 查询号码信息 (1-49)
  zodiac <名> - 查询生肖信息
  draw [N]    - 模拟开码 (N期，默认1期)
  history [N] - 查看历史记录 (最近N期)
  stats       - 查看统计信息
  analyze     - 综合分析报告
  predict     - AI预测参考
  help        - 显示帮助
  quit        - 退出
        """)

        while True:
            try:
                user_input = input("\n🎯 请输入命令> ").strip()
                if not user_input:
                    continue

                parts = user_input.split()
                cmd = parts[0].lower()

                if cmd in ("quit", "exit", "q"):
                    print("再见！🐲")
                    break
                elif cmd == "card":
                    print(self.show_card())
                elif cmd == "number":
                    if len(parts) > 1:
                        try:
                            num = int(parts[1])
                            print(self.query_number(num))
                        except ValueError:
                            print("请输入有效数字 (1-49)")
                    else:
                        print("用法: number <号码>")
                elif cmd == "zodiac":
                    if len(parts) > 1:
                        print(self.query_zodiac(parts[1]))
                    else:
                        print("用法: zodiac <生肖名>")
                elif cmd == "draw":
                    count = int(parts[1]) if len(parts) > 1 else 1
                    count = min(count, 100)
                    print(self.simulate_draw(count))
                elif cmd == "history":
                    n = int(parts[1]) if len(parts) > 1 else 10
                    print(self.show_history(n))
                elif cmd == "stats":
                    print(self.show_statistics())
                elif cmd == "analyze":
                    print(self.analyze())
                elif cmd == "predict":
                    print(self.predict())
                elif cmd == "help":
                    print("""
可用命令:
  card        - 查看完整生肖卡(含波色、属性)
  number <N>  - 查询号码详细信息 (1-49)
  zodiac <名> - 查询生肖详细信息 (鼠/牛/虎...)
  draw [N]    - 模拟开码N期 (默认1期，最多100期)
  history [N] - 查看最近N期历史记录
  stats       - 查看统计信息(频率/遗漏/热冷)
  analyze     - 生成综合分析报告
  predict     - AI智能预测参考
  quit        - 退出程序
                    """)
                else:
                    print(f"未知命令: {cmd}，输入 help 查看可用命令")

            except KeyboardInterrupt:
                print("\n再见！🐲")
                break
            except Exception as e:
                print(f"错误: {e}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="十二生肖49码 Agent")
    parser.add_argument("--year", type=int, default=datetime.now().year, help="年份")
    parser.add_argument("--cmd", type=str, help="直接执行命令")
    args = parser.parse_args()

    agent = ZodiacAgent(year=args.year)

    if args.cmd:
        cmd = args.cmd.lower()
        if cmd == "card":
            print(agent.show_card())
        elif cmd == "predict":
            if not agent.engine.get_history():
                agent.simulate_draw(50)
            print(agent.predict())
        elif cmd == "analyze":
            if not agent.engine.get_history():
                agent.simulate_draw(50)
            print(agent.analyze())
        elif cmd.startswith("draw"):
            parts = cmd.split()
            n = int(parts[1]) if len(parts) > 1 else 1
            print(agent.simulate_draw(n))
        else:
            print(f"未知命令: {cmd}")
    else:
        agent.run_interactive()


if __name__ == "__main__":
    main()
