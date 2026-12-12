"""重绘 Figure 1（框架总览）与 Figure 7（证据阶梯），纳入 L0 并对齐 BMC 版定位。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["svg.fonttype"] = "none"

OUT = r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study/figures"

GREEN_F, GREEN_E = "#E8F5E9", "#2E7D32"
BLUE_F, BLUE_E = "#E3F2FD", "#1565C0"
ORANGE_F, ORANGE_E = "#FFF3E0", "#E65100"
GREY_F, GREY_E = "#F5F5F5", "#616161"
YELLOW_F, YELLOW_E = "#FFFDE7", "#F9A825"


def box(ax, x, y, w, h, fc, ec, lw=1.6, r=0.012):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle=f"round,pad=0,rounding_size={r}",
                                linewidth=lw, facecolor=fc, edgecolor=ec))


def arrow(ax, x1, y1, x2, y2, color="#37474F", lw=1.6):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=15, linewidth=lw, color=color,
                                 shrinkA=2, shrinkB=2))


# ================= Figure 7 =================
LEVELS = [
    ("L0", "Design identifiability", "which contrasts the design actually identifies",
     "temporal progression", ORANGE_F, ORANGE_E),
    ("L1", "Technical reproducibility", "ranking stable across cohorts and units (ρ = 0.48–0.96)",
     "individual edges (Jaccard = 0.000)", GREEN_F, GREEN_E),
    ("L2", "Biological coherence", "14/15 known stroke TFs recovered; target OR 15–110",
     "the myelin axis in the sorted cohort", GREEN_F, GREEN_E),
    ("L3", "Cross-species convergence", "SOX10→myelin OR = 27; human blood q = 1.1×10⁻⁸",
     "a tissue-level, cell-specific reading", BLUE_F, BLUE_E),
    ("L4", "Translational hypotheses", "HDAC inhibitors and statins reverse the signature",
     "efficacy; permutation p ≈ 0.33", GREEN_F, GREEN_E),
    ("L5", "Directional causal support", "program-level, where the lineage matches",
     "edge-level causality; off-context nulls", ORANGE_F, ORANGE_E),
]

fig, ax = plt.subplots(figsize=(7.4, 8.8))
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")

ax.text(0.5, 0.985, "Figure 7 · Evidence ladder (L0–L5)", ha="center", va="top",
        fontsize=13, fontweight="bold", color="#1A1A1A")

top, bottom = 0.945, 0.055
n = len(LEVELS)
gap = 0.016
h = (top - bottom - gap * (n - 1)) / n
x0, w = 0.14, 0.75

for i, (code, name, sup, nos, fc, ec) in enumerate(LEVELS):
    y = top - h - i * (h + gap)
    box(ax, x0, y, w, h, fc, ec)
    ax.text(x0 + 0.022, y + h * 0.70, code, fontsize=12.5, fontweight="bold",
            color=ec, va="center")
    ax.text(x0 + 0.088, y + h * 0.76, name, fontsize=9.6, fontweight="bold",
            color="#1A1A1A", va="center")
    ax.text(x0 + 0.088, y + h * 0.46, "supports  " + sup, fontsize=7.9,
            color="#1B5E20", va="center")
    ax.text(x0 + 0.088, y + h * 0.19, "does not support  " + nos, fontsize=7.9,
            color="#B71C1C", va="center")
    if i < n - 1:
        arrow(ax, x0 + w / 2, y - 0.002, x0 + w / 2, y - gap + 0.002,
              color="#546E7A", lw=1.3)

arrow(ax, 0.082, top - h, 0.082, bottom + h, color=GREEN_E, lw=2.0)
ax.text(0.052, (top + bottom) / 2, "evidence confidence", rotation=90,
        ha="center", va="center", fontsize=8.2, color=GREEN_E)

box(ax, 0.14, 0.004, 0.75, 0.036, YELLOW_F, YELLOW_E, lw=1.0)
ax.text(0.515, 0.022, "No level validates an individual edge; edge-level results do not reproduce.",
        ha="center", va="center", fontsize=7.6, color="#5D4037")

fig.savefig(f"{OUT}/figure7_evidence_ladder_bmc.png", dpi=300, bbox_inches="tight")
fig.savefig(f"{OUT}/figure7_evidence_ladder_bmc.svg", bbox_inches="tight")
plt.close(fig)
print("wrote figure7")


# ================= Figure 1 =================
fig, ax = plt.subplots(figsize=(7.8, 6.0))
ax.set_xlim(0, 1)
ax.set_ylim(0.19, 1.0)
ax.axis("off")

ax.text(0.5, 0.988, "Decomposing TF–target coupling change on a fixed prior",
        ha="center", va="top", fontsize=12.4, fontweight="bold", color="#1A1A1A")
ax.text(0.5, 0.952, "a descriptive decomposition with a stated boundary, not a perturbation predictor",
        ha="center", va="top", fontsize=8.4, style="italic", color="#455A64")

box(ax, 0.03, 0.848, 0.44, 0.068, GREY_F, GREY_E, lw=1.2)
ax.text(0.25, 0.893, "Accuracy-first lineage", ha="center", fontsize=8.6,
        fontweight="bold", color="#37474F")
ax.text(0.25, 0.866, "predicts expression; residual is per gene", ha="center",
        fontsize=7.3, color="#546E7A")

box(ax, 0.53, 0.848, 0.44, 0.068, GREEN_F, GREEN_E, lw=1.6)
ax.text(0.75, 0.893, "This framework", ha="center", fontsize=8.6,
        fontweight="bold", color=GREEN_E)
ax.text(0.75, 0.866, "reports coupling change on named edges", ha="center",
        fontsize=7.3, color="#37474F")
arrow(ax, 0.477, 0.882, 0.523, 0.882, color="#37474F", lw=1.8)

steps = [
    ("Input", "multi-timepoint scRNA-seq\n+ fixed directed prior", BLUE_F, BLUE_E),
    ("ΔW", "differential Pearson correlation,\nrestricted to prior edges", BLUE_F, BLUE_E),
    ("Report", "annotated edge set, its evidence\nlevel and its boundary", ORANGE_F, ORANGE_E),
]
sy, sw, sh_ = 0.700, 0.28, 0.100
for i, (t, d, fc, ec) in enumerate(steps):
    x = 0.03 + i * 0.335
    box(ax, x, sy, sw, sh_, fc, ec, lw=1.4)
    ax.text(x + sw / 2, sy + sh_ * 0.73, t, ha="center", fontsize=9.4,
            fontweight="bold", color=ec)
    ax.text(x + sw / 2, sy + sh_ * 0.30, d, ha="center", fontsize=7.0, color="#37474F")
    if i < 2:
        arrow(ax, x + sw + 0.008, sy + sh_ / 2, x + 0.335 - 0.008, sy + sh_ / 2,
              color="#37474F", lw=1.5)

arrow(ax, 0.5, 0.694, 0.5, 0.658, color="#37474F", lw=1.5)

CARDS = [
    ("L0", "Design identifiability", "which contrasts the design\nactually identifies",
     "temporal progression", ORANGE_F, ORANGE_E),
    ("L1", "Technical reproducibility", "ranking ρ = 0.48–0.96 across\ncohorts and statistical units",
     "individual edges", GREEN_F, GREEN_E),
    ("L2", "Biological coherence", "14/15 known stroke TFs\nrecovered; target OR 15–110",
     "myelin axis (not evaluable)", GREEN_F, GREEN_E),
    ("L3", "Cross-species convergence", "SOX10→myelin OR = 27\nin the human prior",
     "tissue-level reading", BLUE_F, BLUE_E),
    ("L4", "Translational hypotheses", "HDAC inhibitors and statins\nreverse the signature",
     "efficacy; permutation p ≈ 0.33", GREEN_F, GREEN_E),
    ("L5", "Directional causal support", "program-level, where\nthe lineage matches",
     "edge-level causality", ORANGE_F, ORANGE_E),
]
cw, ch = 0.305, 0.150
for i, (code, name, sup, nos, fc, ec) in enumerate(CARDS):
    col, row = i % 3, i // 3
    x = 0.03 + col * 0.33
    y = 0.485 - row * 0.180
    box(ax, x, y, cw, ch, fc, ec, lw=1.5)
    ax.text(x + 0.014, y + ch * 0.865, code, fontsize=10.5, fontweight="bold",
            color=ec, va="center")
    ax.text(x + 0.014, y + ch * 0.640, name, fontsize=7.5, fontweight="bold",
            color="#1A1A1A", va="center")
    ax.text(x + 0.014, y + ch * 0.335, sup, fontsize=6.4, color="#1B5E20",
            va="center", linespacing=1.35)
    ax.text(x + 0.014, y + ch * 0.075, "not: " + nos, fontsize=6.4, color="#B71C1C",
            va="center")

box(ax, 0.03, 0.208, 0.94, 0.060, YELLOW_F, YELLOW_E, lw=1.0)
ax.text(0.5, 0.238,
        "A fixed graph need not improve prediction accuracy.\nIt makes a per-edge, annotatable and falsifiable quantity reportable.",
        ha="center", va="center", fontsize=7.1, color="#5D4037", linespacing=1.5)

fig.savefig(f"{OUT}/figure1_framework_bmc.png", dpi=300, bbox_inches="tight")
fig.savefig(f"{OUT}/figure1_framework_bmc.svg", bbox_inches="tight")
plt.close(fig)
print("wrote figure1")
