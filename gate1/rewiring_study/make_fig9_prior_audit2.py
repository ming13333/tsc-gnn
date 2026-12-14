# -*- coding: utf-8 -*-
"""Figure 9 / Table S14（v2，2026-12-14）：先验特异性与深度审计。

(A) 原始 counts  (B) 深度残差化  (C) log1p-CPM —— 匹配随机先验的 fold 分布
(D) 特异性阶梯：real / random 比值（含配对打乱、时间对照、两个分层、深度对齐、纯深度伪对照）
(E) 纯深度伪对照分布（两臂生物学平衡，只差深度）

输出：figures/figure9_prior_audit.{png,svg} + _fig9_stats.md（9 行 Table S14）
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
UNI = load("_feas_injury_raw_real_uniform_ds300_200rand.json")
PSE = load("_feas_injury_raw_real_pseudo_ds300_200rand.json")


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

ladder = [(lab, s) for lab, s, _ in panels]
if "all" in SHF:
    ladder.append(("log1p-CPM, TF pairing shuffled", stats(SHF["all"])))
if "all" in TIM:
    ladder.append(("log1p-CPM, time contrast", stats(TIM["all"])))
if "Mg" in LOG:
    ladder.append(("log1p-CPM, microglia", stats(LOG["Mg"])))
if "EC" in LOG:
    ladder.append(("log1p-CPM, endothelium", stats(LOG["EC"])))
if "all" in UNI:
    ladder.append(("Raw counts, depth matched (300/cell)", stats(UNI["all"])))
if "all" in PSE:
    ladder.append(("Raw counts, depth-only contrast", stats(PSE["all"])))

print("=== ladder ===")
for lab, s in ladder:
    print("%-40s real=%.2f random=%.2f±%.2f p=%.4f ratio=%.3f n=%d" %
          (lab, s["real"], s["mean"], s["sd"], s["p"], s["ratio"], s["n"]))

# ---------------- figure ----------------
fig = plt.figure(figsize=(7.2, 8.2))
gs = fig.add_gridspec(3, 3, height_ratios=[1.0, 1.35, 1.0], hspace=0.62, wspace=0.34)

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
LBLX = 1.275
for y, (lab, s) in zip(ypos, ladder):
    sig = s["p"] < 0.01
    ax.plot([1.0, s["ratio"]], [y, y], color=GREY, lw=0.8, alpha=0.40, zorder=1)
    ax.scatter([s["ratio"]], [y], s=42, color=(BLUE if sig else RED), zorder=3)
    ax.text(LBLX, y,
            "%.2f×  (%s)" % (s["ratio"], ("p = %.3f" % s["p"]) if s["p"] >= 0.001 else "p < 0.001"),
            va="center", fontsize=7.2, color=DARK)
ax.axvline(1.0, color=DARK, lw=1.0, ls="--")
ax.text(1.008, -0.92, "no specific excess", fontsize=6.8, color=GREY, ha="left", va="center")
ax.set_yticks(ypos)
ax.set_yticklabels([l for l, _ in ladder], fontsize=7.4)
ax.set_xlim(0.80, 1.47)
ax.set_xlabel("Curated prior / matched random prior (ratio of edge-set excess)")
ax.set_title("(D) Specificity of the edge-set excess: contrast, prior structure, design and stratum",
             loc="left", fontsize=9.2)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.set_ylim(-1.05, len(ladder) - 0.25)

# panel E
ax = fig.add_subplot(gs[2, :])
if "all" in PSE:
    s = stats(PSE["all"])
    f = np.array(PSE["all"]["folds"], float)
    bins = np.linspace(min(f.min(), s["real"]) * 0.99, max(f.max(), s["real"]) * 1.01, 26)
    ax.hist(f, bins=bins, color=GREEN, alpha=0.32, edgecolor=GREEN, linewidth=0.5,
            label="matched random priors")
    ax.axvline(s["real"], color=DARK, lw=1.5)
    ax.axvline(stats(RAW["all"])["real"], color=RED, lw=1.3, ls="--")
    ymax = ax.get_ylim()[1]
    ax.set_ylim(0, ymax * 1.18)
    ax.text(stats(RAW["all"])["real"] + 0.06, ymax * 0.98, "real injury contrast 9.14×",
            fontsize=7, color=RED, va="top", ha="left")
    ax.set_title("(E) Depth-only contrast: arms balanced for injury (2 sham + 2 stroke each), "
                 "differing only in sequencing depth — prior %.2f× vs random %.2f× (p = %.3f)"
                 % (s["real"], s["mean"], s["p"]), loc="left", fontsize=8.4)
    ax.set_xlabel("Edge-set excess (fold)")
    ax.set_ylabel("Matched random priors")
    ax.text(0.985, 0.94, "n = %d\np = %.3f" % (s["n"], s["p"]), transform=ax.transAxes,
            va="top", ha="right", fontsize=7.2,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=GREY, lw=0.5))
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7)

out_png = os.path.join(FIGDIR, "figure9_prior_audit.png")
out_svg = os.path.join(FIGDIR, "figure9_prior_audit.svg")
fig.savefig(out_png, dpi=300, bbox_inches="tight")
fig.savefig(out_svg, format="svg", bbox_inches="tight")
plt.close(fig)
print("saved", out_png, "|", out_svg)

# ---------------- Table S14 ----------------
md = ["| Edge set / contrast | Normalisation | E | At floor | Real excess | Matched random priors (n) | Mean ± SD | 2.5–97.5 % | Random above real | p | Real / random | Same sign |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
spec = [("2 d sham vs 2 d stroke", "Raw counts", RAW, "all", "97%"),
        ("2 d sham vs 2 d stroke", "Depth-residualised", RES, "all", "82%"),
        ("2 d sham vs 2 d stroke", "log1p-CPM", LOG, "all", "80%"),
        ("2 d sham vs 2 d stroke, TF pairing shuffled", "log1p-CPM", SHF, "all", "80%"),
        ("2 d stroke vs 14 d stroke", "log1p-CPM", TIM, "all", "42%"),
        ("2 d sham vs 2 d stroke, microglia", "log1p-CPM", LOG, "Mg", "85%"),
        ("2 d sham vs 2 d stroke, endothelium", "log1p-CPM", LOG, "EC", "84%"),
        ("2 d sham vs 2 d stroke, depth matched to 300 counts/cell", "Raw counts (thinned)", UNI, "all", "58%"),
        ("Depth-only contrast, arms balanced for injury (2 sham + 2 stroke each)", "Raw counts (thinned)", PSE, "all", "94%")]
for lab, norm, src, key, pos in spec:
    if key not in src:
        print("skip", lab, norm)
        continue
    s = stats(src[key])
    o = src[key]
    md.append("| %s | %s | %d | %d | %.2f× | %d | %.2f ± %.2f | %.2f–%.2f | %d | %s | %.2f | %s |"
              % (lab, norm, o.get("E", 0), o.get("floor", 0), s["real"], s["n"], s["mean"], s["sd"],
                 s["q025"], s["q975"], s["gt"],
                 ("%.4f" % s["p"]) if s["p"] > 0.001 else "0.000999", s["ratio"], pos))
md.append("")
md.append("Fold = k / (2E/70), where k is the number of edges reaching the permutation floor and 2E/70 the "
          "expectation under label exchangeability; p = (1 + #{random fold > real fold}) / (1 + n), the strict "
          "convention (the ≥ convention gives 0.101 for microglia and 0.730 for endothelium and changes no conclusion). In the two depth-matched rows E is the number of locked edges still estimable after "
          "thinning (3,697 locked), so these folds are comparable to the other rows only through the "
          "real/random ratio.")
open(os.path.join(BASE, "_fig9_stats.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("wrote _fig9_stats.md (%d rows)" % (len(md) - 3))
