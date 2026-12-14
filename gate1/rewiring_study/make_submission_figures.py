#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 figures/ 下的图件转成投稿系统可用的 EPS + TIFF。

做法：
  · EPS 走矢量路径（SVG → cairosvg → EPS），分辨率无关，满足出版社对"line art"的要求；
  · TIFF 走位图路径（PNG → Pillow，LZW 压缩，写入 300 dpi 元数据），作为备用格式。
    不放大像素：TIFF 的物理尺寸 = 像素 / 300 dpi，均 ≤ 170 mm 或可整体缩放。
输出到 figures/submission/，命名 Fig1.EPS … Fig8.EPS、FigS1/FigS2。
"""
import os, sys, glob
import cairosvg
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "figures")
DST = os.path.join(FIG, "submission")
os.makedirs(DST, exist_ok=True)

# 标签 → (svg, png)。主图 1–8、补充图 S1–S2。
PAIRS = [
    ("Fig1", "figure1_framework_bmc.svg", "figure1_framework_bmc.png"),
    ("Fig2", "figure2_prediction_benchmark.svg", "figure2_prediction_benchmark.png"),
    ("Fig3", "figure3_rewiring_heatmaps.svg", "figure3_rewiring_heatmaps.png"),
    ("Fig4", "figure4_cross_species.svg", "figure4_cross_species.png"),
    ("Fig5", "figure5_drug_reversal.svg", "figure5_drug_reversal.png"),
    ("Fig6", "figure6_L5_triangulation.svg", "figure6_L5_triangulation.png"),
    ("Fig7", "figure7_evidence_ladder_bmc.svg", "figure7_evidence_ladder_bmc.png"),
    ("Fig8", "cellchat_rewiring_heatmap.svg", "cellchat_rewiring_heatmap.png"),
    ("Fig9", "figure9_prior_audit.svg", "figure9_prior_audit.png"),
    ("FigS1", "figureS1_pc_correction.svg", "figureS1_pc_correction.png"),
    ("FigS2", "supp_fig_s2_cellchat_24h_48h.svg", "supp_fig_s2_cellchat_24h_48h.png"),
]

rows = []
for tag, svg, png in PAIRS:
    ps = os.path.join(FIG, svg)
    pt = os.path.join(FIG, png)
    eps_out = os.path.join(DST, tag + ".eps")
    tif_out = os.path.join(DST, tag + ".tif")

    ok_eps = ok_tif = "-"
    if os.path.exists(ps):
        try:
            cairosvg.svg2eps(url=ps, write_to=eps_out, background_color="white")
            with open(eps_out, "rb") as f:
                head = f.read(4)
            ok_eps = "EPS" if head[:4] == b"%!PS" else "BAD"
        except Exception as e:
            ok_eps = f"ERR {type(e).__name__}"
    else:
        ok_eps = "no svg"

    if os.path.exists(pt):
        im = Image.open(pt).convert("RGB")
        w, h = im.size
        # 声明的 dpi 使物理宽度落在 170 mm（BMC 整栏）以内，且不低于 300：
        # dpi 只写元数据、不重采样像素，等于把"按此 dpi 打印即为整栏宽"写进文件。
        dpi = max(300, int(round(w / (170 / 25.4))))
        im.save(tif_out, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
        ok_tif = f"{w}x{h} @{dpi}dpi = {w/dpi*25.4:.0f}x{h/dpi*25.4:.0f} mm"
    else:
        ok_tif = "no png"

    rows.append((tag, ok_eps, os.path.getsize(eps_out) // 1024 if ok_eps == "EPS" else "-",
                 ok_tif, os.path.getsize(tif_out) // 1024 if ok_tif.startswith(("1", "2", "3", "4", "5", "6", "7", "8", "9")) else "-"))

w = max(len(r[0]) for r in rows)
print(f"{'tag':{w}}  {'EPS':5} {'KB':>6}  {'TIFF (px / 物理尺寸)':s}  {'KB':>6}")
for r in rows:
    print(f"{r[0]:{w}}  {r[1]:5} {str(r[2]):>6}  {r[3]:s}  {str(r[4]):>6}")

bad = [r for r in rows if r[1] != "EPS"]
print("\nEPS 失败:", bad if bad else "无")
print("输出目录:", DST)
