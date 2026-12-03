# -*- coding: utf-8 -*-
"""生成《原神》月曜/星烁反应拆解用的分析示意图。

这些图是按公开公式计算的示意图，不是游戏实机截图。
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).resolve().parent.parent / "images"
OUT.mkdir(parents=True, exist_ok=True)
INK = "#1f2933"
GRID = "#d9dee3"
MOON = "#6b5bd2"
STAR = "#2f7fb5"
AMP = "#c0504d"
CAT = "#4f8a5b"
AGG = "#8a6d3b"


def em_curves() -> None:
    em = np.linspace(0, 1200, 601)
    amp = 2.78 * em / (em + 1400)
    cat = 16.0 * em / (em + 2000)
    quick = 5.0 * em / (em + 1200)
    moon = 6.0 * em / (em + 2000)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.2), dpi=200)

    for ax in (ax1, ax2):
        ax.grid(True, color=GRID, linewidth=0.7, alpha=0.9)
        ax.set_xlabel("元素精通")
        ax.spines[["top", "right"]].set_visible(False)

    ax1.plot(em, amp * 100, color=AMP, lw=2.2, label="增幅（蒸发/融化）")
    ax1.plot(em, quick * 100, color=CAT, lw=2.2, label="激化（超/蔓激化）")
    ax1.plot(em, moon * 100, color=MOON, lw=2.8, label="月曜 / 星烁")
    ax1.set_ylim(0, 300)
    ax1.set_ylabel("元素精通提供的伤害加成（%）")
    ax1.set_title("增伤型：月/星与增幅、激化同量级", fontsize=11, color=INK)
    ax1.legend(frameon=False, fontsize=9, loc="upper left")
    for x in (400, 800):
        y = 6 * x / (x + 2000) * 100
        ax1.scatter([x], [y], color=MOON, s=22, zorder=5)
        ax1.annotate(f"{y:.0f}%", (x, y), textcoords="offset points",
                     xytext=(6, -12), fontsize=8.5, color=MOON)

    ax2.plot(em, cat * 100, color=AGG, lw=2.6, label="剧变（超载/感电等）")
    ax2.set_ylim(0, 650)
    ax2.set_ylabel("元素精通提供的伤害加成（%）")
    ax2.set_title("基数型：剧变的斜率更陡，但基础值不同", fontsize=11, color=INK)
    ax2.legend(frameon=False, fontsize=9, loc="upper left")
    ax2.annotate("600%", (1200, 600), textcoords="offset points",
                 xytext=(-42, -4), fontsize=8.5, color=AGG)

    fig.suptitle("图 1｜四类反应的“元素精通→伤害加成”曲线（按公开公式计算）",
                 fontsize=12.5, color=INK, y=1.02)
    fig.text(0.01, -0.04,
             "公式：增幅 2.78EM/(EM+1400)；激化 5EM/(EM+1200)；月/星 6EM/(EM+2000)；剧变 16EM/(EM+2000)。"
             "纵轴是“反应强度”中的精通项，不是最终伤害倍率，不能跨类直接比较绝对值。",
             fontsize=7.8, color="#5b6770")
    fig.tight_layout()
    fig.savefig(OUT / "fig1_em_curves.png", bbox_inches="tight")
    plt.close(fig)


def moon_contribution() -> None:
    labels = ["第 1 贡献者", "第 2 贡献者", "第 3 贡献者", "第 4 贡献者"]
    weights = np.array([1.0, 0.5, 1 / 12, 1 / 12])
    shares = weights / weights.sum() * 100
    colors = [MOON, "#8d7fe0", "#b9b0ea", "#d8d3f2"]

    fig, ax = plt.subplots(figsize=(9.4, 2.7), dpi=200)
    left = 0.0
    for label, share, color in zip(labels, shares, colors):
        ax.barh([0], [share], left=left, color=color, height=0.55,
                edgecolor="white", linewidth=1.2)
        ax.text(left + share / 2, 0, f"{share:.0f}%", ha="center", va="center",
                color="white" if share > 12 else INK, fontsize=10, fontweight="bold")
        left += share
    ax.set_xlim(0, 100)
    ax.set_yticks([])
    ax.set_xlabel("一次“反应月”伤害中，各角色贡献的权重占比（四人队）")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(True, axis="x", color=GRID, linewidth=0.7)
    ax.set_title("图 2｜反应月伤害的贡献权重：前两位占 90%", fontsize=12.5, color=INK, pad=14)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in colors]
    ax.legend(handles, [f"{l}（×{w:.3g}）" for l, w in zip(labels, weights)],
              frameon=False, fontsize=8.5, ncol=4, loc="upper center",
              bbox_to_anchor=(0.5, -0.42))
    fig.text(0.01, -0.16,
             "权重规则：最高 1、第二 1/2、第三与第四各 1/12。"
             "若只有两名角色参与，占比为 67% / 33%。来源：巴哈姆特社区实测整理（B 级）。",
             fontsize=7.8, color="#5b6770")
    fig.tight_layout()
    fig.savefig(OUT / "fig2_moon_contribution.png", bbox_inches="tight")
    plt.close(fig)


def star_stack() -> None:
    stacks = np.arange(0, 13)
    coef = np.where(stacks == 0, 1.0, 1.4 + 0.05 * stacks)
    dmg = np.where(stacks == 0, 20.0, 28.0 + stacks)

    fig, ax1 = plt.subplots(figsize=(9.4, 4.0), dpi=200)
    ax1.axvspan(4, 8, color="#e8f1f7", alpha=0.9, zorder=0)
    ax1.plot(stacks, coef, color=STAR, lw=2.4, marker="o", ms=3.5, label="星超导反应系数")
    ax1.set_xlabel("极星辉域内 4 秒窗口的记录层数")
    ax1.set_ylabel("反应系数", color=STAR)
    ax1.set_ylim(0.9, 2.1)
    ax1.tick_params(axis="y", labelcolor=STAR)
    ax1.grid(True, color=GRID, linewidth=0.7)

    ax2 = ax1.twinx()
    ax2.plot(stacks, dmg, color="#d08a2e", lw=1.8, ls="--", marker="s", ms=3,
             label="普通冰/雷增伤（%）")
    ax2.set_ylabel("普通冰/雷元素伤害加成（%）", color="#a5671c")
    ax2.set_ylim(15, 45)
    ax2.tick_params(axis="y", labelcolor="#a5671c")
    ax2.spines[["top"]].set_visible(False)

    ax1.axvline(12, color="#8a939b", lw=0.9, ls=":")
    ax1.annotate("上限 12 层\n系数 ×2.0 / 普通增伤 40%", (12, 2.0), textcoords="offset points",
                 xytext=(-106, -26), fontsize=8, color="#455a64")
    ax1.annotate("当前队伍常见区间\n4—8 层", (6, 1.72), textcoords="offset points",
                 xytext=(-70, 18), fontsize=8, color="#455a64")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, frameon=False,
               fontsize=8.5, loc="lower right")
    ax1.set_title("图 3｜星超导的层数—系数曲线：上限是给未来角色留的", fontsize=12.5,
                  color=INK, pad=12)
    fig.text(0.01, -0.05,
             "系数：0 层为 1.0；≥1 层为 1.4+0.05×层数；12 层封顶 2.0。"
             "普通冰/雷增伤：0 层 20%；≥1 层为 28%+层数%；12 层封顶 40%。"
             "星超导伤害只吃系数与精通区，不吃这条普通增伤。"
             "4—8 层为 2026 年 7 月社区实战观察（B 级），非官方统计。",
             fontsize=7.8, color="#5b6770")
    fig.tight_layout()
    fig.savefig(OUT / "fig3_star_stack.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    em_curves()
    moon_contribution()
    star_stack()
    for path in sorted(OUT.glob("fig*.png")):
        print(path.name, path.stat().st_size)
