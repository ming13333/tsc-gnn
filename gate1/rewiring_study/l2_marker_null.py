# -*- coding: utf-8 -*-
"""L2 的 marker 富集：表达/检出匹配零分布（2026-12-14，A 路线 decision 5）。

对象：池化 q<0.05 显著边的靶基因集合（70 个去重靶，落在 6,897 基因空间内）。
零分布：按「最小检出率分箱」抽同样大小的随机靶集（与先验审计同一套分箱），2,000 次。
输出：_l2_marker_null.json + 控制台表。
"""
import csv, json, math
import numpy as np
from pathlib import Path

BASE = Path(r"C:/D/workbuddy/科研/虚拟敲除/gate1/rewiring_study")
MARKERS = {
    "Oligodendrocyte": ["Mbp", "Mog", "Olig2", "Plp1", "Cnp"],
    "Neuron": ["Snap25", "Syt1", "Rbfox3", "Slc17a7", "Gabbr1"],
    "Microglia": ["Cx3cr1", "Tmem119", "Aif1", "Itgam", "P2ry12", "Siglech"],
}
NRAND = 2000
SEED = 2026
THRESH = 0.05

rows = list(csv.DictReader(open(BASE / "rewiring_full.csv", encoding="utf-8")))
qcols = [c for c in rows[0] if c.startswith("q_pooled")]
targets = sorted({r["target"] for r in rows if any(float(r[c]) < THRESH for c in qcols)})

det = {}
for r in csv.DictReader(open(BASE / "gene_detection_rates.csv", encoding="utf-8")):
    det[r["gene"]] = min(float(r[k]) for k in ("sham", "24h", "2d", "14d"))

universe = sorted(det)
U = set(universe)
T = [g for g in targets if g in U]
print("池化 q<%.2f 的靶基因：%d 个，落入 6,897 空间 %d 个" % (THRESH, len(targets), len(T)))

# 检出率分箱（与先验审计一致）
edges_bins = [0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75]
bins = {}
for g in universe:
    b = int(np.digitize(det[g], edges_bins))
    bins.setdefault(b, []).append(g)
pools = {b: np.array(v) for b, v in bins.items()}
tbins = [int(np.digitize(det[g], edges_bins)) for g in T]

rng = np.random.default_rng(SEED)


def or_at(Tset, M):
    M = set(M) & U
    Ts = Tset & U
    a = len(Ts & M)
    b = len(Ts) - a
    c = len(M) - a
    d = len(U) - a - b - c
    if b * c == 0:
        return float("inf"), a
    return (a * d) / (b * c), a


out = {}
for name, M in MARKERS.items():
    M_in = sorted(set(M) & U)
    obs_or, obs_hit = or_at(set(T), M)
    null = []
    for _ in range(NRAND):
        picked, seen = [], set()
        for b in tbins:
            cand = pools.get(b)
            if cand is None or len(cand) == 0:
                cand = pools[max(pools)]
            for _try in range(30):
                g = cand[rng.integers(len(cand))]
                if g not in seen:
                    break
            seen.add(g)
            picked.append(g)
        no, _ = or_at(set(picked), M)
        null.append(no if np.isfinite(no) else 1e6)
    null = np.array(null, float)
    ge = int((null >= obs_or - 1e-9).sum())
    p = (1 + ge) / (1 + NRAND)
    out[name] = dict(markers_total=len(M), markers_in_space=len(M_in),
                     markers_present=M_in, hits=obs_hit, n_targets=len(T),
                     odds_ratio=(None if not np.isfinite(obs_or) else round(obs_or, 2)),
                     null_median=round(float(np.median(null)), 2),
                     null_q975=round(float(np.percentile(null, 97.5)), 2),
                     exceed=ge, n=NRAND, emp_p=round(p, 4))
    print("%-16s 空间内 %d/%d 个 marker，命中 %d/%d 靶 → OR %s；匹配零分布中位 %s（97.5%% %s），超出 %d/%d，p = %.4f"
          % (name, len(M_in), len(M), obs_hit, len(T),
             out[name]["odds_ratio"], out[name]["null_median"], out[name]["null_q975"], ge, NRAND, p))

json.dump({"threshold_q": THRESH, "n_targets": len(T), "n_rand": NRAND, "seed": SEED,
           "results": out}, open(BASE / "_l2_marker_null.json", "w", encoding="utf-8"), indent=1)
print("saved _l2_marker_null.json")
