# -*- coding: utf-8 -*-
"""make_graphical_abstract.py — 生成 iScience / Cell Press Graphical Abstract。

严格按 Cell Press Graphical Abstract Guidelines：
  - 尺寸：5.5 inches square @ 300 dpi  ⇒ 1650 × 1650 px
  - 字体：Arial，12–16 pt（指南明确：小于 12 pt 在线不可读）
  - 文件：TIFF / PDF / JPG  → 导出 PDF + TIFF + PNG
  - 内容：单面板；**不得包含任何数据项（data items），全部须为图形形式**
  - 叙事：清晰的起点与终点，自上而下/自左向右
  - 原则：简单标签、文字极简、只讲一个点、无干扰元素

本文只讲一个点：
  **卒中后的调控重连在「主调控因子层级」可重现，在「单条边层级」不可重现**，
  生物学落点是炎症–血管–缺氧轴，并在独立数据集里得到确认。
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle

plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.family"] = "Arial"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

# Cell Press 配色倾向：柔和、不刺眼；此处沿用返修后稿件的主色
BLUE = "#1F4E79"
TEAL = "#1B7F79"
RED = "#A93226"
GREY = "#5D6D7E"
LIGHT = "#E8EDF2"
PALE = "#F4F7FA"
DARK = "#111111"

FS_TITLE = 15
FS_HEAD = 13
FS_LABEL = 12.5
FS_SMALL = 12          # 指南下限，不再低


def box(fig, x, y, w, h, ec, fc="white", lw=1.4, rad=0.018, z=2):
    fig.add_artist(FancyBboxPatch((x, y), w, h,
                   boxstyle=f"round,pad=0.004,rounding_size={rad}",
                   fc=fc, ec=ec, lw=lw, zorder=z))


def arrow(fig, p1, p2, color=GREY, lw=1.8, rad=0.0, ms=12, z=4):
    fig.add_artist(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=ms,
                                   color=color, lw=lw, zorder=z,
                                   connectionstyle=f"arc3,rad={rad}"))


def build():
    fig = plt.figure(figsize=(5.5, 5.5))
    fig.patch.set_facecolor("white")

    # ── 标题（两行）──────────────────────────────────────────
    # 几何约束：标题 va="top" @0.985，两行 13 pt × linespacing 1.25
    #   → 高度 = 2×13×1.25/72/5.5 = 0.0821 版心比例
    #   → 标题底缘 = 0.985 − 0.0821 = 0.9029
    #   → ① 面板上边框须 ≤ 0.895（留 ≥ 0.008 版心比例 = 13 px @300dpi 的间隙）
    TITLE_TOP = 0.985
    TITLE_FS = 13
    TITLE_LS = 1.25
    _t_h = 2 * TITLE_FS * TITLE_LS / 72.0 / 5.5
    TITLE_BOTTOM = TITLE_TOP - _t_h
    P1_TOP_MAX = TITLE_BOTTOM - 0.008
    P1_H = 0.112
    P1_Y = P1_TOP_MAX - P1_H                     # ① 面板左下角

    fig.text(0.5, TITLE_TOP,
             "Stroke rewiring: reproducible at the\nmaster-regulator level, not per edge",
             ha="center", va="top", fontsize=TITLE_FS, color=DARK, weight="bold",
             linespacing=TITLE_LS)

    # ① 面板内部元素随 P1_Y 平移（相对 0.790 的偏移量）
    dy = P1_Y - 0.790

    # ── ① 拼接的卒中时间轴（生物学语境：小鼠脑）────────────────
    box(fig, 0.055, P1_Y, 0.89, P1_H, BLUE, fc=PALE)
    fig.text(0.078, 0.876 + dy, "1", ha="center", va="center", fontsize=FS_SMALL,
             color="white", weight="bold",
             bbox=dict(boxstyle="circle,pad=0.20", fc=BLUE, ec="none"))
    fig.text(0.118, 0.876 + dy, "Stitched mouse stroke time course", ha="left", va="center",
             fontsize=FS_HEAD, color=BLUE, weight="bold")
    fig.text(0.930, 0.876 + dy, "3 cohorts", ha="right", va="center",
             fontsize=FS_SMALL, color=GREY, style="italic")

    xs = [0.140, 0.355, 0.570, 0.785]
    labs = ["sham", "24 h", "2 d", "14 d"]
    fig.add_artist(plt.Line2D([0.118, 0.882], [0.828 + dy, 0.828 + dy],
                              color=GREY, lw=1.6, zorder=3))
    for x, lb in zip(xs, labs):
        fig.add_artist(Circle((x, 0.828 + dy), 0.011, fc="white", ec=BLUE, lw=1.6, zorder=4))
        fig.text(x, 0.803 + dy, lb, ha="center", va="center", fontsize=FS_LABEL, color=DARK)

    # ── ② 固定调控图上的虚拟扰动 ───────────────────────────────
    box(fig, 0.055, 0.578, 0.89, 0.172, TEAL, fc=PALE)
    fig.text(0.078, 0.724, "2", ha="center", va="center", fontsize=FS_SMALL,
             color="white", weight="bold",
             bbox=dict(boxstyle="circle,pad=0.20", fc=TEAL, ec="none"))
    fig.text(0.118, 0.724, "Virtual perturbation on a fixed graph",
             ha="left", va="center", fontsize=FS_HEAD, color=TEAL, weight="bold")

    # 小图：TF 节点 → 靶基因节点（整体下移，给节点标签留出空间）
    tfx, tfy = 0.150, [0.646, 0.624, 0.602]
    tgx, tgy = 0.305, [0.657, 0.639, 0.621, 0.603]
    for yt in tfy:
        for yg in tgy:
            fig.add_artist(plt.Line2D([tfx + 0.017, tgx - 0.009], [yt, yg],
                                      color="#9BB4C9", lw=0.9, zorder=3))
    for yt in tfy:
        fig.add_artist(Circle((tfx, yt), 0.018, fc=TEAL, ec="white", lw=1.1, zorder=5))
    for yg in tgy:
        fig.add_artist(Circle((tgx, yg), 0.013, fc="white", ec=GREY, lw=1.3, zorder=5))
    # 标签紧贴节点上缘（节点顶 0.675 / 0.670），且与节标题底缘（≈0.708）留出间隙
    fig.text(tfx, 0.676, "regulators", ha="center", va="bottom",
             fontsize=FS_SMALL, color=TEAL)
    fig.text(tgx, 0.676, "targets", ha="center", va="bottom", fontsize=FS_SMALL, color=GREY)

    # ΔW 定义（三行分列，行距按 12 pt 字高留 0.008 以上间隙）
    fig.text(0.372, 0.684, "ΔW  =  coupling(t2) − coupling(t1)", ha="left", va="center",
             fontsize=FS_LABEL, color=DARK)
    fig.text(0.372, 0.646, "computed per TF → target edge,", ha="left", va="center",
             fontsize=FS_SMALL, color=GREY)
    fig.text(0.372, 0.608, "within each time window", ha="left", va="center",
             fontsize=FS_SMALL, color=GREY)

    arrow(fig, (0.50, 0.575), (0.50, 0.548), color=GREY, lw=2.0, ms=14)

    # ── ③ 层级对比：边级 vs 主调控因子级 ───────────────────────
    box(fig, 0.055, 0.345, 0.415, 0.198, RED, fc="#FDF4F3")
    fig.text(0.078, 0.512, "Single edges", ha="left", va="center",
             fontsize=FS_HEAD, color=RED, weight="bold")
    fig.text(0.078, 0.484, "not reproducible", ha="left", va="center",
             fontsize=FS_LABEL, color=RED)
    rng = np.random.default_rng(7)
    for _ in range(26):
        cx, cy = rng.uniform(0.100, 0.430), rng.uniform(0.358, 0.468)
        ang = rng.uniform(0, np.pi)
        r = rng.uniform(0.012, 0.030)
        fig.add_artist(plt.Line2D([cx - r*np.cos(ang), cx + r*np.cos(ang)],
                                  [cy - r*np.sin(ang), cy + r*np.sin(ang)],
                                  color=RED, lw=1.3, alpha=0.65, ls=(0, (2.5, 2)), zorder=4))

    box(fig, 0.530, 0.345, 0.415, 0.198, BLUE, fc="#F1F6FB")
    fig.text(0.553, 0.512, "Master regulators", ha="left", va="center",
             fontsize=FS_HEAD, color=BLUE, weight="bold")
    fig.text(0.553, 0.484, "reproducible", ha="left", va="center",
             fontsize=FS_LABEL, color=BLUE)
    for i, w in enumerate([0.235, 0.205, 0.180, 0.150, 0.120]):
        y = 0.458 - i * 0.022
        fig.add_artist(Rectangle((0.560, y - 0.011), 0.235, 0.015,
                                 fc="none", ec="#C6D4E2", lw=0.7, zorder=3))
        fig.add_artist(Rectangle((0.560, y - 0.011), w, 0.015,
                                 fc=BLUE, ec="none", alpha=0.90 - i * 0.13, zorder=4))

    arrow(fig, (0.50, 0.342), (0.50, 0.315), color=GREY, lw=2.0, ms=14)

    # ── ④ 恢复出的轴 + 独立验证 ────────────────────────────────
    box(fig, 0.055, 0.112, 0.89, 0.195, TEAL, fc="#F0F7F6")
    fig.text(0.078, 0.281, "3", ha="center", va="center", fontsize=FS_SMALL,
             color="white", weight="bold",
             bbox=dict(boxstyle="circle,pad=0.20", fc=TEAL, ec="none"))
    fig.text(0.118, 0.281, "One rewired axis, confirmed independently",
             ha="left", va="center", fontsize=FS_HEAD, color=TEAL, weight="bold")

    chips = [("inflammatory", "CEBPB · MYC", "#A93226"),
             ("vascular", "ERG · GATA2", "#1F4E79"),
             ("hypoxic", "EPAS1", "#B9770E")]
    for i, (name, tfs, col) in enumerate(chips):
        x = 0.085 + i * 0.293
        # 注意：白底框的 zorder 必须低于文字，否则会把文字盖住
        box(fig, x, 0.140, 0.263, 0.102, col, fc="white", lw=1.5, rad=0.014, z=2)
        fig.text(x + 0.132, 0.216, name, ha="center", va="center",
                 fontsize=FS_LABEL, color=col, weight="bold", zorder=6)
        fig.text(x + 0.132, 0.183, tfs, ha="center", va="center",
                 fontsize=FS_SMALL, color=DARK, zorder=6)

    # ── 页脚：诚实的阴性结果（唯一一处"限制"说明）──────────────
    fig.text(0.5, 0.055,
             "The fixed graph does not outperform a linear baseline at prediction —\n"
             "the contribution is interpretability.",
             ha="center", va="center", fontsize=FS_SMALL, color=GREY,
             style="italic", linespacing=1.35)

    # ── 导出（Cell Press 偏好 TIFF / PDF / JPG）────────────────
    pdf = os.path.join(OUT, "graphical_abstract.pdf")
    tif = os.path.join(OUT, "graphical_abstract.tif")
    png = os.path.join(OUT, "graphical_abstract.png")
    fig.savefig(pdf, dpi=300)
    fig.savefig(tif, dpi=300, pil_kwargs={"compression": "tiff_lzw"})
    fig.savefig(png, dpi=300)
    plt.close(fig)

    # Cell Press 的 TIFF 要求 RGB 色彩模式；matplotlib 默认导出 RGBA，
    # 带 alpha 通道的 TIFF 在 Editorial Manager 里可能被拒 → 压白底转 RGB。
    from PIL import Image
    for p in (tif, png):
        im = Image.open(p)
        if im.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", im.size, (255, 255, 255))
            bg.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[-1])
            bg.save(p, **({"compression": "tiff_lzw"} if p.endswith(".tif") else {}))
            im = Image.open(p)
        print(f"  {os.path.basename(p)}  mode={im.mode}  {im.size[0]}x{im.size[1]}")

    for p in (pdf, tif, png):
        print(f"  saved {os.path.basename(p)}  {os.path.getsize(p)/1024:.0f} KB")
    print("  目标尺寸 5.5 in square @300 dpi = 1650 x 1650 px")


if __name__ == "__main__":
    build()
