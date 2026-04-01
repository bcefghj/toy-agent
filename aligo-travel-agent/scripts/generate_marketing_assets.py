#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成小红书 / GitHub 宣传用配图（预算图、功能图、封面、架构示意）
运行: pip install -r scripts/requirements-marketing.txt && python scripts/generate_marketing_assets.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)

# 与真实跑通示例「三亚 3 天 2 晚」预算数据一致（便于对照）
BUDGET = {
    "交通": {"amount": 3200, "percent": 53, "detail": "往返机票 + 当地交通"},
    "住宿": {"amount": 1100, "percent": 18, "detail": "2 晚舒适酒店"},
    "餐饮": {"amount": 960, "percent": 16, "detail": "3 天三餐"},
    "活动": {"amount": 764, "percent": 13, "detail": "门票 + 体验项目"},
}
TOTAL = sum(v["amount"] for v in BUDGET.values())
COLORS = ["#6366f1", "#10b981", "#f59e0b", "#ef4444"]


def _font_path():
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
    ]
    for p in candidates:
        if os.path.isfile(p):
            return p
    return None


def setup_matplotlib_zh():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fp = _font_path()
    if fp:
        from matplotlib import font_manager

        font_manager.fontManager.addfont(fp)
        name = font_manager.FontProperties(fname=fp).get_name()
        plt.rcParams["font.sans-serif"] = [name, "DejaVu Sans"]
    else:
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    return plt


def chart_pie_detailed():
    plt = setup_matplotlib_zh()
    import matplotlib.pyplot as plt_module

    labels = list(BUDGET.keys())
    amounts = [BUDGET[k]["amount"] for k in labels]
    percents = [BUDGET[k]["percent"] for k in labels]
    explode = (0.02, 0.02, 0.02, 0.06)

    fig, ax = plt_module.subplots(figsize=(10, 8), facecolor="#f8fafc")
    ax.set_facecolor("#f8fafc")

    wedges, texts, autotexts = ax.pie(
        amounts,
        labels=None,
        autopct="",
        colors=COLORS,
        explode=explode,
        shadow=False,
        startangle=90,
        wedgeprops={"linewidth": 2, "edgecolor": "white"},
    )

    ax.set_title(
        "AliGo 差旅助手 · 预算构成示意\n（示例：三亚 3 天 2 晚 · 2 人 · 总预算 ¥{:,}）".format(TOTAL),
        fontsize=16,
        fontweight="bold",
        pad=20,
    )

    legend_labels = [
        f"{labels[i]}  ¥{amounts[i]:,}  ({percents[i]}%)\n{BUDGET[labels[i]]['detail']}"
        for i in range(len(labels))
    ]
    ax.legend(
        wedges,
        legend_labels,
        title="费用明细",
        loc="center left",
        bbox_to_anchor=(1.05, 0.5),
        fontsize=10,
    )

    fig.text(
        0.5,
        0.02,
        "开源项目 aligo-travel-agent · 数据为模型生成示例，仅供参考",
        ha="center",
        fontsize=9,
        color="#64748b",
    )
    fig.tight_layout()
    fig.savefig(OUT / "02_budget_pie.png", dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt_module.close(fig)
    print("Wrote", OUT / "02_budget_pie.png")


def chart_bar_comparison():
    plt = setup_matplotlib_zh()
    import matplotlib.pyplot as plt_module

    labels = list(BUDGET.keys())
    amounts = [BUDGET[k]["amount"] for k in labels]

    fig, ax = plt_module.subplots(figsize=(10, 6), facecolor="#ffffff")
    bars = ax.bar(labels, amounts, color=COLORS, edgecolor="white", linewidth=2, zorder=3)
    ax.set_ylabel("金额（元）", fontsize=12)
    ax.set_title("各项花费对比 · 一眼看懂钱花在哪", fontsize=15, fontweight="bold", pad=16)
    ax.yaxis.grid(True, linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    for b, a in zip(bars, amounts):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 40, f"¥{a:,}", ha="center", fontsize=11, fontweight="bold")
    ax.set_ylim(0, max(amounts) * 1.18)
    fig.text(0.5, 0.01, "AliGo 智能差旅助手 · MiniMax M2.7 多智能体", ha="center", fontsize=9, color="#64748b")
    fig.tight_layout()
    fig.savefig(OUT / "03_budget_bar.png", dpi=150, bbox_inches="tight")
    plt_module.close(fig)
    print("Wrote", OUT / "03_budget_bar.png")


def chart_combo_dashboard():
    """单张「信息图」：左饼图右柱状 + 底部说明"""
    plt = setup_matplotlib_zh()
    import matplotlib.pyplot as plt_module
    from matplotlib.gridspec import GridSpec

    labels = list(BUDGET.keys())
    amounts = [BUDGET[k]["amount"] for k in labels]

    fig = plt_module.figure(figsize=(14, 8), facecolor="#0f172a")
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1, 0.35], width_ratios=[1, 1.1], hspace=0.35, wspace=0.25)

    ax_pie = fig.add_subplot(gs[0, 0], facecolor="#1e293b")
    ax_pie.pie(
        amounts,
        labels=labels,
        colors=COLORS,
        autopct=lambda p: f"{p:.0f}%",
        textprops={"color": "white", "fontsize": 11},
        wedgeprops={"linewidth": 2, "edgecolor": "#1e293b"},
    )
    ax_pie.set_title("费用占比", color="white", fontsize=13, fontweight="bold", pad=12)

    ax_bar = fig.add_subplot(gs[0, 1], facecolor="#1e293b")
    ax_bar.barh(labels[::-1], amounts[::-1], color=COLORS[::-1], height=0.55)
    ax_bar.set_xlabel("元", color="#94a3b8")
    ax_bar.tick_params(colors="#e2e8f0", labelsize=11)
    ax_bar.set_facecolor("#1e293b")
    for spine in ax_bar.spines.values():
        spine.set_color("#334155")
    ax_bar.set_title("金额对比", color="white", fontsize=13, fontweight="bold", pad=12)
    ax_bar.grid(axis="x", linestyle="--", alpha=0.25, color="#64748b")

    ax_txt = fig.add_subplot(gs[1, :], facecolor="#0f172a")
    ax_txt.axis("off")
    bullet = (
        "· 一句话出行程：目的地 + 天数 + 人数 + 预算\n"
        "· 自动拆预算：交通 / 住宿 / 餐饮 / 活动 一目了然\n"
        "· 多智能体协作：意图识别 → 规划师 → 预算分析 → 问答\n"
        "· 开源可部署：FastAPI + 网页端 + MiniMax / 任意 OpenAI 兼容 API"
    )
    ax_txt.text(
        0.5,
        0.55,
        bullet,
        ha="center",
        va="center",
        fontsize=12,
        color="#e2e8f0",
        linespacing=1.7,
        family="sans-serif",
    )
    ax_txt.text(
        0.5,
        0.08,
        f"示例总预算 ¥{TOTAL:,}  ·  GitHub: bcefghj/aligo-travel-agent",
        ha="center",
        fontsize=10,
        color="#64748b",
    )

    fig.suptitle(
        "AliGo 智能差旅助手 · 预算可视化看板（演示数据）",
        fontsize=16,
        fontweight="bold",
        color="white",
        y=0.98,
    )
    fig.savefig(OUT / "04_budget_dashboard.png", dpi=160, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt_module.close(fig)
    print("Wrote", OUT / "04_budget_dashboard.png")


def image_features_grid():
    from PIL import Image, ImageDraw, ImageFont

    W, H = 1080, 1440
    img = Image.new("RGB", (W, H), "#f1f5f9")
    draw = ImageDraw.Draw(img)

    fp = _font_path()
    try:
        font_title = ImageFont.truetype(fp, 44) if fp else ImageFont.load_default()
        font_h = ImageFont.truetype(fp, 32) if fp else ImageFont.load_default()
        font_b = ImageFont.truetype(fp, 26) if fp else ImageFont.load_default()
        font_s = ImageFont.truetype(fp, 22) if fp else ImageFont.load_default()
    except OSError:
        font_title = font_h = font_b = font_s = ImageFont.load_default()

    # 顶部渐变条
    for y in range(120):
        t = y / 120
        r = int(79 + (55 - 79) * t)
        g = int(70 + (48 - 70) * t)
        b = int(229 + (163 - 229) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    draw.text((48, 36), "AliGo 能做什么？", fill="white", font=font_title)

    cards = [
        ("🎯 意图识别", "快慢车道：规则秒级路由\n复杂句子交给大模型", "#eef2ff", "#4f46e5"),
        ("🗺️ 行程规划", "按天排活动、餐厅、酒店\n结构化 JSON 可二次编辑", "#ecfdf5", "#059669"),
        ("📊 预算分析", "饼图 + 柱状图 + 三档方案\n省钱贴士直接可抄", "#fffbeb", "#d97706"),
        ("💬 旅行问答", "天气、交通、攻略随口问\n流式输出像真人助理", "#fdf2f8", "#db2777"),
    ]
    y0 = 160
    ch = 280
    gap = 24
    x = 48
    w = W - 96

    for i, (title, body, bg, accent) in enumerate(cards):
        y = y0 + i * (ch + gap)
        draw.rounded_rectangle([x, y, x + w, y + ch], radius=20, fill=bg, outline="#e2e8f0", width=2)
        draw.rectangle([x, y, x + 8, y + ch], fill=accent)
        draw.text((x + 32, y + 28), title, fill="#0f172a", font=font_h)
        for li, line in enumerate(body.split("\n")):
            draw.text((x + 32, y + 88 + li * 36), line, fill="#334155", font=font_b)

    draw.text(
        (48, H - 100),
        "开源 · 本地部署 · 换 Key 即用  →  GitHub 搜 aligo-travel-agent",
        fill="#64748b",
        font=font_s,
    )
    img.save(OUT / "05_features_xhs.png", "PNG", optimize=True)
    print("Wrote", OUT / "05_features_xhs.png")


def image_cover_xhs():
    from PIL import Image, ImageDraw, ImageFont

    W, H = 1080, 1440
    img = Image.new("RGB", (W, H), "#1e1b4b")
    draw = ImageDraw.Draw(img)
    fp = _font_path()
    try:
        f1 = ImageFont.truetype(fp, 56) if fp else ImageFont.load_default()
        f2 = ImageFont.truetype(fp, 34) if fp else ImageFont.load_default()
        f3 = ImageFont.truetype(fp, 26) if fp else ImageFont.load_default()
    except OSError:
        f1 = f2 = f3 = ImageFont.load_default()

    for y in range(H):
        t = y / H
        r = int(30 + 15 * t)
        g = int(27 + 40 * t)
        b = int(75 + 80 * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    draw.text((60, 180), "出差旅行", fill="#e0e7ff", font=f2)
    draw.text((60, 240), "一句话搞定", fill="#ffffff", font=f1)
    draw.text((60, 330), "行程 + 预算 + 图表", fill="#a5b4fc", font=f2)

    box_y = 480
    draw.rounded_rectangle([48, box_y, W - 48, box_y + 380], radius=24, fill="#312e81", outline="#6366f1", width=2)
    lines = [
        "「我想去三亚 3 天 2 晚，两人预算 6000」",
        "",
        "→ 自动出：逐日行程卡片",
        "→ 自动出：费用饼图 / 柱状图",
        "→ 左栏实时显示多智能体协作链",
    ]
    yy = box_y + 40
    for line in lines:
        draw.text((80, yy), line, fill="#e0e7ff", font=f3)
        yy += 48

    draw.text((60, H - 120), "#开源 #AI助手 #差旅 #旅行规划", fill="#818cf8", font=f3)
    draw.text((60, H - 70), "GitHub: bcefghj/aligo-travel-agent", fill="#c7d2fe", font=f3)

    img.save(OUT / "01_cover_xhs.png", "PNG", optimize=True)
    print("Wrote", OUT / "01_cover_xhs.png")


def image_architecture():
    from PIL import Image, ImageDraw, ImageFont

    W, H = 1200, 900
    img = Image.new("RGB", (W, H), "#f8fafc")
    draw = ImageDraw.Draw(img)
    fp = _font_path()
    try:
        ft = ImageFont.truetype(fp, 28) if fp else ImageFont.load_default()
        fb = ImageFont.truetype(fp, 22) if fp else ImageFont.load_default()
    except OSError:
        ft = fb = ImageFont.load_default()

    def box(x, y, w, h, title, sub, color):
        draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=color, outline="#cbd5e1", width=2)
        draw.text((x + 16, y + 14), title, fill="#0f172a", font=ft)
        if sub:
            draw.text((x + 16, y + 52), sub, fill="#475569", font=fb)

    draw.text((40, 24), "技术架构示意（与阿里商旅 AliGo 思路对齐）", fill="#0f172a", font=ft)

    box(40, 80, 220, 100, "用户", "浏览器 / 移动端", "#e0e7ff")
    draw.text((280, 120), "SSE 流式", fill="#64748b", font=fb)

    box(380, 70, 280, 120, "FastAPI", "编排 + 会话 + 静态页", "#dbeafe")
    draw.text((690, 120), "路由", fill="#64748b", font=fb)

    box(760, 70, 400, 120, "Orchestrator", "主规划智能体", "#fef3c7")

    y2 = 240
    agents = [
        (40, "IntentAgent", "快慢车道意图", "#fce7f3"),
        (310, "PlannerAgent", "行程 JSON", "#d1fae5"),
        (580, "BudgetAgent", "费用拆解", "#cffafe"),
        (850, "QAAgent", "流式问答", "#ede9fe"),
    ]
    for i, (x, t, s, c) in enumerate(agents):
        box(x, y2, 250, 110, t, s, c)

    box(40, 400, 1120, 200, "LLM 层（OpenAI 兼容）", "MiniMax M2.7 · 自动剥离模型思考块 · JSON 行程 / 预算解析", "#e2e8f0")
    box(40, 640, 1120, 220, "前端展示", "Chart.js 饼图/柱状图 · 思考链 · Markdown 回复 · 行程卡片", "#f1f5f9")

    img.save(OUT / "06_architecture.png", "PNG", optimize=True)
    print("Wrote", OUT / "06_architecture.png")


def image_ui_mock():
    """网页界面结构示意（非真实截图，便于无头环境宣传）"""
    from PIL import Image, ImageDraw, ImageFont

    W, H = 1200, 900
    img = Image.new("RGB", (W, H), "#f8fafc")
    draw = ImageDraw.Draw(img)
    fp = _font_path()
    try:
        f = ImageFont.truetype(fp, 24) if fp else ImageFont.load_default()
        fs = ImageFont.truetype(fp, 18) if fp else ImageFont.load_default()
    except OSError:
        f = fs = ImageFont.load_default()

    # 顶栏
    draw.rectangle([0, 0, W, 56], fill="#4f46e5")
    draw.text((24, 14), "AliGo 智能差旅助手    MiniMax M2.7    Multi-Agent", fill="white", font=f)

    # 左栏 思考链
    draw.rectangle([0, 56, 260, H], fill="#f1f5f9")
    draw.text((20, 72), "智能体协作链", fill="#0f172a", font=f)
    steps = ["分析需求…", "识别意图：行程规划", "行程规划师规划中…", "预算分析师计算中…"]
    y = 120
    for s in steps:
        draw.rounded_rectangle([16, y, 244, y + 44], radius=8, fill="white", outline="#e2e8f0")
        draw.text((28, y + 10), s, fill="#475569", font=fs)
        y += 56

    # 主聊天区
    draw.rectangle([260, 56, W, H], fill="#ffffff")
    draw.rounded_rectangle([300, 80, 900, 140], radius=12, fill="#4f46e5")
    draw.text((320, 100), "我想去三亚 3 天 2 晚，两人预算 6000", fill="white", font=fs)
    draw.rounded_rectangle([300, 160, 1050, 400], radius=12, fill="#f1f5f9", outline="#e2e8f0")
    draw.text((320, 180), "回复区：行程摘要 + Markdown", fill="#334155", font=fs)
    draw.text((320, 220), "下方：逐日行程卡片（活动 / 餐饮 / 酒店）", fill="#334155", font=fs)
    draw.text((320, 260), "再下方：饼图 + 柱状图（Chart.js）", fill="#334155", font=fs)

    draw.text((300, 430), "（本图为结构示意，实际效果请本地运行 python run.py 打开 http://localhost:8000）", fill="#94a3b8", font=fs)

    img.save(OUT / "07_ui_mock.png", "PNG", optimize=True)
    print("Wrote", OUT / "07_ui_mock.png")


def main():
    print("Output dir:", OUT)
    chart_pie_detailed()
    chart_bar_comparison()
    chart_combo_dashboard()
    image_cover_xhs()
    image_features_grid()
    image_architecture()
    image_ui_mock()
    print("Done. 共 7 张 PNG，可用于 GitHub / 小红书。")


if __name__ == "__main__":
    main()
