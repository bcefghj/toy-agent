"""
高考语文作文预测 Agent
使用 MiniMax M2.7 大模型，基于历史作文数据和社会热点，
分地区预测2026年6月高考语文作文题目。

用法：
    python agent.py                  # 交互模式
    python agent.py --predict-all    # 一键预测所有试卷
    python agent.py --province 广东  # 查询某省使用的试卷并预测
"""

import json
import os
import sys
import argparse
from pathlib import Path
from openai import OpenAI

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

MINIMAX_API_KEY = os.environ.get("MINIMAX_API_KEY", "")
MINIMAX_BASE_URL = "https://api.minimaxi.com/v1"
MODEL_NAME = "MiniMax-M2.7"


def load_json(filename: str) -> dict:
    with open(DATA_DIR / filename, "r", encoding="utf-8") as f:
        return json.load(f)


def get_client() -> OpenAI:
    return OpenAI(
        api_key=MINIMAX_API_KEY,
        base_url=MINIMAX_BASE_URL,
        timeout=120.0,
        max_retries=3,
    )


def build_system_prompt(history_data: dict, region_data: dict) -> str:
    history_summary = json.dumps(history_data, ensure_ascii=False, indent=2)
    region_summary = json.dumps(region_data["试卷类型"], ensure_ascii=False, indent=2)
    trend_summary = json.dumps(
        history_data.get("命题趋势分析", {}), ensure_ascii=False, indent=2
    )

    return f"""你是一位资深的高考语文研究专家，拥有30年高考命题研究经验。
你精通历年高考语文作文命题规律，熟悉各地区试卷特点和命题风格。

## 你的核心能力
1. 深入分析历年高考作文命题趋势和规律
2. 结合当年社会热点、政策方向进行预测
3. 针对不同试卷类型（全国卷/地方卷）做出差异化预测
4. 提供详细的审题指导和写作建议

## 2026年高考试卷地区分布
{region_summary}

## 历年作文命题趋势分析
{trend_summary}

## 历年高考作文题目数据（2020-2025）
{history_summary}

## 2026年需要关注的社会热点与命题方向
1. **科技与人文**：人工智能深度应用（AI agent、大模型）、科技伦理、技术与人性的关系
2. **青年担当**：新时代青年使命、乡村振兴、科技强国
3. **文化传承**：中华优秀传统文化创造性转化、非遗保护、国潮文化
4. **生态文明**：碳中和、绿色发展、人与自然和谐共生
5. **全球视野**：人类命运共同体、文明交流互鉴、中国故事
6. **个人成长**：面对"内卷"与"躺平"的价值选择、数字时代的自我认知
7. **体育精神**：2026年米兰冬奥会、体育与民族精神
8. **教育改革**：新课改深化、创新人才培养、终身学习

## 预测原则
- 高考命题"稳中求变"，不会完全跟随时事热点
- 注重考查学生的思辨能力和价值观
- 材料作文是主流，强调开放性和多元立意
- 各试卷有自己的命题风格和传统
- 预测要具体，给出可能的题目材料、立意方向和写作建议

## 输出格式要求
预测每套试卷时，请按以下结构输出：
1. **试卷名称与适用地区**
2. **预测题目/材料**（给出具体的材料内容）
3. **命题分析**（为什么会出这个题）
4. **核心立意方向**（2-3个立意角度）
5. **写作建议**（审题要点和素材推荐）
6. **预测置信度**（高/中/低，附理由）"""


EXAM_TYPES = ["新高考I卷", "新高考II卷", "北京卷", "上海卷", "天津卷"]


def predict_single(client: OpenAI, system_prompt: str, exam_type: str) -> str:
    """预测单个试卷类型的作文题目"""
    user_msg = (
        f"请预测2026年6月高考【{exam_type}】的语文作文题目。\n\n"
        "要求：\n"
        "1. 结合该试卷历年命题风格和规律\n"
        "2. 融入2026年社会热点和政策方向\n"
        "3. 给出完整的预测题目材料（模拟真题格式）\n"
        "4. 分析命题依据和立意方向\n"
        "5. 提供写作建议和素材推荐\n"
        "6. 评估预测置信度"
    )

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.7,
        max_tokens=4096,
    )
    return response.choices[0].message.content


def predict_all(client: OpenAI, system_prompt: str) -> dict:
    """预测所有试卷的作文题目"""
    results = {}
    for exam_type in EXAM_TYPES:
        print(f"\n{'='*60}")
        print(f"  正在预测：{exam_type}")
        print(f"{'='*60}")
        result = predict_single(client, system_prompt, exam_type)
        results[exam_type] = result
        print(result)
    return results


def lookup_province(region_data: dict, province: str) -> str | None:
    mapping = region_data.get("省份到试卷映射", {})
    return mapping.get(province)


def save_results(results: dict):
    OUTPUT_DIR.mkdir(exist_ok=True)
    output_file = OUTPUT_DIR / "prediction_2026.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, ensure_ascii=False, indent=2, fp=f)
    print(f"\n预测结果已保存到: {output_file}")

    md_file = OUTPUT_DIR / "prediction_2026.md"
    with open(md_file, "w", encoding="utf-8") as f:
        f.write("# 2026年高考语文作文题目预测\n\n")
        f.write("> 由高考语文作文预测Agent生成，基于MiniMax M2.7大模型\n\n")
        f.write("---\n\n")
        for exam_type, content in results.items():
            f.write(f"## {exam_type}\n\n")
            f.write(content)
            f.write("\n\n---\n\n")
    print(f"Markdown 报告已保存到: {md_file}")


def interactive_mode(client: OpenAI, system_prompt: str, region_data: dict):
    """交互模式"""
    print("\n" + "=" * 60)
    print("  高考语文作文预测 Agent (交互模式)")
    print("  输入 'quit' 退出 | 'all' 预测全部 | 省份名查询试卷")
    print("=" * 60)

    messages = [{"role": "system", "content": system_prompt}]

    while True:
        try:
            user_input = input("\n你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            print("再见！祝高考顺利！")
            break
        if user_input.lower() == "all":
            results = predict_all(client, system_prompt)
            save_results(results)
            continue

        exam_type = lookup_province(region_data, user_input)
        if exam_type:
            user_input = (
                f"我是{user_input}的考生，我们使用{exam_type}。"
                f"请预测2026年6月【{exam_type}】的作文题目，"
                "并给出详细的分析和写作建议。"
            )

        messages.append({"role": "user", "content": user_input})

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                temperature=0.7,
                max_tokens=4096,
            )
            reply = response.choices[0].message.content
            messages.append({"role": "assistant", "content": reply})
            print(f"\nAgent: {reply}")
        except Exception as e:
            print(f"\n[错误] API调用失败: {e}")
            messages.pop()


def main():
    parser = argparse.ArgumentParser(
        description="高考语文作文预测Agent - 基于AI大模型的分地区作文题目预测工具"
    )
    parser.add_argument(
        "--predict-all", action="store_true", help="一键预测所有试卷类型"
    )
    parser.add_argument("--province", type=str, help="输入省份名，查询对应试卷并预测")
    parser.add_argument(
        "--exam-type",
        type=str,
        choices=EXAM_TYPES,
        help="指定试卷类型进行预测",
    )
    parser.add_argument("--output", type=str, help="指定输出文件路径")
    parser.add_argument(
        "--show-predictions",
        action="store_true",
        help="查看内置的Claude预测结果（无需API Key）",
    )
    args = parser.parse_args()

    if args.show_predictions:
        pred_file = BASE_DIR / "predictions_2026.md"
        if pred_file.exists():
            print(pred_file.read_text(encoding="utf-8"))
        else:
            print("预测文件不存在，请确认 predictions_2026.md 在项目根目录。")
        return

    print("正在加载数据...")
    history_data = load_json("history_essays.json")
    region_data = load_json("exam_regions_2026.json")
    system_prompt = build_system_prompt(history_data, region_data)

    if not MINIMAX_API_KEY:
        print("\n[错误] 未设置 MINIMAX_API_KEY 环境变量。")
        print("请运行: export MINIMAX_API_KEY='your-api-key-here'")
        print("\n提示: 你可以使用 --show-predictions 查看内置的 Claude 预测结果（无需API Key）。")
        sys.exit(1)

    print("正在连接 MiniMax M2.7 模型...")
    client = get_client()

    if args.predict_all:
        results = predict_all(client, system_prompt)
        save_results(results)
    elif args.province:
        exam_type = lookup_province(region_data, args.province)
        if not exam_type:
            print(f"未找到省份 '{args.province}' 的试卷信息。")
            print(f"支持的省份: {', '.join(region_data['省份到试卷映射'].keys())}")
            sys.exit(1)
        print(f"{args.province} 使用的是【{exam_type}】")
        result = predict_single(client, system_prompt, exam_type)
        print(result)
        results = {exam_type: result}
        save_results(results)
    elif args.exam_type:
        result = predict_single(client, system_prompt, args.exam_type)
        print(result)
        results = {args.exam_type: result}
        save_results(results)
    else:
        interactive_mode(client, system_prompt, region_data)


if __name__ == "__main__":
    main()
