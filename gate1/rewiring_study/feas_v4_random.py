# -*- coding: utf-8 -*-
"""第 2 条预实验：真实 A+B 先验 vs 匹配随机先验（保 TF 出度 + 端点检出率分箱）。

口径严格照搬 run_w2_sample_level.py：原始 counts、A+B、逐库 Pearson -> Fisher-z ->
4 库均值差、C(8,4)=70 分配。只读，不写稿件。
"""
import os, csv, gzip, itertools, math, time
from collections import defaultdict
import numpy as np

ROOT = r"C:/D/workbuddy/科研/虚拟敲除/gate1"
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
DET_MIN = 0.01
NRAND = int(os.environ.get("NRAND", "5"))
t0 = time.time()

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
grp = defaultdict(list)
for r in libs:
    grp[(r["timepoint"], r["arm"])].append(r)
LA, LB = grp[("2d", "Sham")], grp[("2d", "Stroke")]
print("libraries: sham %d vs stroke %d" % (len(LA), len(LB)))

# A+B 先验
edges = set()
with open(PRIOR, encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        if r["confidence"] in ("A", "B"):
            s, t = r["source"].strip(), r["target"].strip()
            if s and t and s != t:
                edges.add((s, t))
edges = sorted(edges)
need = sorted({g for e in edges for g in e})
print("A+B edges %d | unique genes %d" % (len(edges), len(need)))


def load_lib(row):
    gsm = row["gsm"]; d = os.path.join(DATA, gsm)
    metaf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cntf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    needset = set(need)
    rows, barcodes = [], None
    with gzip.open(os.path.join(d, cntf), "rt", encoding="utf-8", errors="replace") as fh:
        first = True
        for line in fh:
            i = line.find(",")
            if i < 0:
                continue
            name = line[:i].strip().strip('"')
            if first:
                barcodes = [b.strip().strip('"') for b in line[i + 1:].strip().split(",")]
                first = False
                continue
            nm = name[1:-1] if name.startswith('"') else name
            if nm not in needset:
                continue
            vals = np.fromstring(line[i + 1:].replace('"', ''), sep=",")
            if vals.size != len(barcodes):
                continue
            rows.append((nm, vals.astype(np.float32)))
    return {nm: v for nm, v in rows}, len(barcodes)


order = LA + LB
mats, ncell = [], []
t1 = time.time()
for r in order:
    d, n = load_lib(r)
    mats.append(d); ncell.append(n)
print("[%.1fs] %d libraries loaded (%d cells)" % (time.time() - t1, len(mats), sum(ncell)))

genes_lib = [list(m.keys()) for m in mats]
gcommon = [g for g in need if all(g in m for m in mats)]
print("genes present in all 8 libraries: %d / %d" % (len(gcommon), len(need)))
gi = {g: i for i, g in enumerate(gcommon)}
G = len(gcommon)
# 拼成 (G, total cells)
X = np.zeros((G, sum(ncell)), np.float32)
for k, m in enumerate(mats):
    off = sum(ncell[:k])
    X[:, off:off + ncell[k]] = np.vstack([m[g] for g in gcommon])
del mats
print("[%.1fs] stacked X %s (%.0f MB)" % (time.time() - t1, X.shape, X.nbytes / 1e6))

det = np.zeros((G, len(ncell)), np.float32)
for k in range(len(ncell)):
    off = sum(ncell[:k])
    det[:, k] = (X[:, off:off + ncell[k]] > 0).mean(1)
mindet = det.min(1)

gi2 = {g: i for i, g in enumerate(gcommon)}
AO = []
for s, t in edges:
    if s in gi2 and t in gi2:
        AO.append((gi2[s], gi2[t]))
print("A+B edges in common gene space: %d / %d" % (len(AO), len(edges)))

combos = list(itertools.combinations(range(8), 4))
M = np.zeros((70, 8))
for ci, c in enumerate(combos):
    M[ci, list(c)] = 1
SHAM_SET = set(range(4))


def evaluate(pairs, tag):
    est = [(i, j) for i, j in pairs
           if mindet[i] >= DET_MIN and mindet[j] >= DET_MIN]
    if not est:
        return None
    E = len(est)
    ti = np.array([p[0] for p in est]); tj = np.array([p[1] for p in est])
    S = np.zeros((E, 8, 6), np.float64)
    for k in range(8):
        off = sum(ncell[:k]); seg = X[:, off:off + ncell[k]]
        A = seg[ti]; B = seg[tj]
        S[:, k, 0] = ncell[k]
        S[:, k, 1] = A.sum(1, dtype=np.float64); S[:, k, 2] = B.sum(1, dtype=np.float64)
        S[:, k, 3] = (A * A).sum(1, dtype=np.float64); S[:, k, 4] = (B * B).sum(1, dtype=np.float64)
        S[:, k, 5] = (A * B).sum(1, dtype=np.float64)
        del A, B
    n, sx, sy, sxx, syy, sxy = [S[..., i] for i in range(6)]
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (n * sxy - sx * sy) / np.sqrt((n * sxx - sx * sx) * (n * syy - sy * sy))
    r[~np.isfinite(r)] = np.nan
    r = np.clip(r, -0.999, 0.999)
    good = np.isfinite(r).all(1)
    r = r[good]
    if r.shape[0] == 0:
        return None
    z = np.arctanh(r)
    obs = np.nanmean(z[:, 4:], 1) - np.nanmean(z[:, :4], 1)
    tot = np.nansum(z, 1)
    sumA = np.where(np.isnan(z), 0.0, z) @ M.T
    dW = (tot[:, None] - sumA) / 4 - sumA / 4
    p = (np.abs(dW) >= np.abs(obs)[:, None] - 1e-12).sum(1) / 70
    Ef = int(good.sum())
    k2 = int((np.abs(p - 2 / 70) < 1e-9).sum())
    exp = 2 * Ef / 70
    return dict(tag=tag, E=Ef, floor=k2, exp=round(exp, 1), fold=round(k2 / exp, 3))


est_real = [(i, j) for i, j in AO if mindet[i] >= DET_MIN and mindet[j] >= DET_MIN]
print("real estimable edges:", len(est_real))
res = [evaluate(AO, "real(AB)")]

rng = np.random.default_rng(2026)
bins = np.digitize(mindet, [0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75])
pool = defaultdict(list)
for gi_, b in enumerate(bins):
    if mindet[gi_] >= DET_MIN:
        pool[b].append(gi_)
print("pool sizes by det bin:", {k: len(v) for k, v in sorted(pool.items())})
outdeg = defaultdict(int)
for i, j in AO:
    outdeg[i] += 1
tf_gi = sorted(outdeg)
for rep in range(NRAND):
    rp = []
    for i, j in est_real:
        b = bins[j]
        cand = pool[b]
        pick = int(cand[rng.integers(len(cand))])
        rp.append((i, pick))
    res.append(evaluate(rp, "rand%d" % (rep + 1)))


# ---- 附加对照 C：source-target 配对完全打乱（保留 TF 出度分布与 target 检出率）----
srcs = [i for i, j in est_real]; tgts = [j for i, j in est_real]
for rep in range(NRAND):
    perm = rng.permutation(len(srcs))
    rp = [(srcs[perm[k]], tgts[k]) for k in range(len(srcs))]
    res.append(evaluate(rp, "shufPair%d" % (rep + 1)))

print("\n%-10s %8s %8s %8s %8s" % ("set", "edges", "floor", "expected", "FOLD"))
for d in res:
    if d:
        print("%-10s %8d %8d %8.1f %8.3f" % (d["tag"], d["E"], d["floor"], d["exp"], d["fold"]))
print("\nelapsed %.1fs" % (time.time() - t0))
import json
json.dump(res, open(os.path.join(ROOT, "rewiring_study", "_feas_random_result.json"), "w"), indent=1)
