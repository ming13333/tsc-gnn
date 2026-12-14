# -*- coding: utf-8 -*-
"""Figure 9 / Table S14：先验特异性审计。

(A) 原始 counts  (B) 深度残差化  (C) log1p-CPM —— 匹配随机先验的 fold 分布
(D) 特异性阶梯：real / random 比值，含配对打乱、时间对照、两个分层

读结果 JSON，不改稿件。输出 figures/figure9_prior_audit.{png,svg} 与 _fig9_stats.md
"""
import os, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(BASE, "figures")

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
    "axes.linewidth": 0.8, "svg.fonttype": "none",
})
BLUE, RED, GREEN, AMBER, GREY, DARK = "#1F4E79", "#A93226", "#1E8449", "#B9770E", "#5D6D7E", "#1a1a1a"


def load(fn):
    p = os.path.join(BASE, fn)
    if not os.path.exists(p):
        print("MISSING", fn)
        return {}
    d = json.load(open(p, encoding="utf-8"))
    d = d if isinstance(d, list) else [d]
    return {o["stratum"]: o for o in d if isinstance(o, dict) and o.get("status") == "ok"}


RAW = load("_feas_injury_raw_400rand.json")
RES = load("_feas_400rand_depthresid.json")
LOG = load("_feas_1000rand_logcpm.json")
SHF = load("_feas_injury_logcpm_shuf_200rand.json")
TIM = load("_feas_time_logcpm_200rand.json")


def stats(o):
    f = np.array(o["folds"], float)
    r = o["real_fold"]
    gt = int((f > r + 1e-9).sum())
    return dict(real=r, mean=f.mean(), sd=f.std(ddof=1), q025=np.percentile(f, 2.5),
                q975=np.percentile(f, 97.5), n=len(f), gt=gt,
                p=(1 + gt) / (1 + len(f)), ratio=r / f.mean(),
                z=(r - f.mean()) / (f.std(ddof=1) + 1e-12))


panels = []
for src, key, lab in [(RAW, "all", "Raw counts"), (RES, "all", "Depth-residualised"), (LOG, "all", "log1p-CPM")]:
    if key in src:
        panels.append((lab, stats(src[key]), src[key]))

print("=== 三种标准化（全部边，损伤对照） ===")
for lab, s, _ in panels:
    print("%-20s n=%4d real=%.3f  random=%.3f±%.3f [%.2f,%.2f]  >=real %d/%d  p=%.4f  ratio=%.3f  z=%.2f"
          % (lab, s["n"], s["real"], s["mean"], s["sd"], s["q025"], s["q975"], s["gt"], s["n"],
             s["p"], s["ratio"], s["z"]))

ladder = []
for lab, s, _ in panels:
    ladder.append((lab, s))
if "all" in SHF:
    s = stats(SHF["all"]); ladder.append(("log1p-CPM, TF pairing shuffled", s))
    print("shuffled pairing      real=%.3f random=%.3f  p=%.4f ratio=%.3f" % (s["real"], s["mean"], s["p"], s["ratio"]))
if "all" in TIM:
    s = stats(TIM["all"]); ladder.append(("log1p-CPM, time contrast", s))
    print("time contrast         real=%.3f random=%.3f  p=%.4f ratio=%.3f" % (s["real"], s["mean"], s["p"], s["ratio"]))
if "Mg" in LOG:
    s = stats(LOG["Mg"]); ladder.append(("log1p-CPM, microglia", s))
if "EC" in LOG:
    s = stats(LOG["EC"]); ladder.append(("log1p-CPM, endothelium", s))

# ---------------- figure ----------------
fig = plt.figure(figsize=(7.2, 6.0))
gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.05], hspace=0.62, wspace=0.34)

cols = [RED, AMBER, BLUE]
tags = ["(A) Raw counts", "(B) Depth-residualised", "(C) log1p-CPM"]
for i, (lab, s, o) in enumerate(panels):
    ax = fig.add_subplot(gs[0, i])
    f = np.array(o["folds"], float)
    bins = np.linspace(min(f.min(), s["real"]) * 0.97, max(f.max(), s["real"]) * 1.02, 25)
    ax.hist(f, bins=bins, color=cols[i], alpha=0.32, edgecolor=cols[i], linewidth=0.5,
            label="matched random priors")
    ax.axvline(s["real"], color=DARK, lw=1.5)
    ax.axvline(s["mean"], color=GREY, lw=1.0, ls=":")
    ymax = ax.get_ylim()[1]
    ax.set_ylim(0, ymax * 1.42)
    lo, hi = ax.get_xlim()
    ax.set_xlim(lo, hi + (hi - lo) * 0.14)
    ax.set_title("%s\nprior %.2f× vs random %.2f×" % (tags[i], s["real"], s["mean"]),
                 loc="left", fontsize=8.4)
    ax.set_xlabel("Edge-set excess (fold)")
    if i == 0:
        ax.set_ylabel("Matched random priors")
    ptxt = "p = %.3f" % s["p"] if s["p"] >= 0.001 else "p < 0.001"
    ax.text(0.975, 0.965, "n = %d\n%s" % (s["n"], ptxt), transform=ax.transAxes,
            va="top", ha="right", fontsize=7.2,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=GREY, lw=0.5))
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7)

# panel D
ax = fig.add_subplot(gs[1, :])
ypos = np.arange(len(ladder))[::-1]
for y, (lab, s) in zip(ypos, ladder):
    sig = s["p"] < 0.01
    ax.plot([1.0, s["ratio"]], [y, y], color=GREY, lw=1.0, alpha=0.45, zorder=1)
    ax.scatter([s["ratio"]], [y], s=42, color=(BLUE if sig else RED), zorder=3)
    ax.text(max(s["ratio"], 1.0) + 0.035, y,
            "%.2f×  (%s)" % (s["ratio"], ("p = %.3f" % s["p"]) if s["p"] >= 0.001 else "p < 0.001"),
            va="center", fontsize=7.2, color=DARK)
ax.axvline(1.0, color=DARK, lw=1.0, ls="--")
ax.text(1.012, -0.62, "no specific excess", fontsize=7, color=GREY)
ax.set_yticks(ypos)
ax.set_yticklabels([l for l, _ in ladder], fontsize=7.4)
ax.set_xlim(0.85, 1.45)
ax.set_xlabel("Curated prior / matched random prior (ratio of edge-set excess)")
ax.set_title("(D) Specificity of the edge-set excess: contrast, prior structure and stratum", loc="left")
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.set_ylim(-0.95, len(ladder) - 0.25)

out_png = os.path.join(FIGDIR, "figure9_prior_audit.png")
out_svg = os.path.join(FIGDIR, "figure9_prior_audit.svg")
fig.savefig(out_png, dpi=300, bbox_inches="tight")
fig.savefig(out_svg, format="svg", bbox_inches="tight")
plt.close(fig)
print("\nsaved", out_png, "|", out_svg)

# ---------------- Table S14 ----------------
md = ["| Edge set / contrast | Normalisation | E | At floor | Real excess | Matched random priors (n) | Mean ± SD | 2.5–97.5 % | Random above real | p | Real / random | Same sign |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
spec = [("2 d sham vs 2 d stroke", "Raw counts", RAW, "all", "97%"),
        ("2 d sham vs 2 d stroke", "Depth-residualised", RES, "all", "82%"),
        ("2 d sham vs 2 d stroke", "log1p-CPM", LOG, "all", "80%"),
        ("2 d sham vs 2 d stroke, TF pairing shuffled", "log1p-CPM", SHF, "all", "80%"),
        ("2 d stroke vs 14 d stroke", "log1p-CPM", TIM, "all", "42%"),
        ("2 d sham vs 2 d stroke, microglia", "log1p-CPM", LOG, "Mg", "85%"),
        ("2 d sham vs 2 d stroke, endothelium", "log1p-CPM", LOG, "EC", "84%")]
for lab, norm, src, key, pos in spec:
    if key not in src:
        continue
    s = stats(src[key])
    o = src[key]
    md.append("| %s | %s | %d | %d | %.2f× | %d | %.2f ± %.2f | %.2f–%.2f | %d | %s | %.2f | %s |"
              % (lab, norm, o.get("E", 0), o.get("floor", 0), s["real"], s["n"], s["mean"], s["sd"],
                 s["q025"], s["q975"], s["gt"],
                 ("%.4f" % s["p"]) if s["p"] > 0.001 else "0.000999", s["ratio"], pos))
open(os.path.join(BASE, "_fig9_stats.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("wrote _fig9_stats.md")
