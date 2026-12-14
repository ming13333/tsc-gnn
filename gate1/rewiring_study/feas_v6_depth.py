# -*- coding: utf-8 -*-
"""第 2 条预实验 · 机制检验：边集超额是否来自两臂测序深度差（而非先验特异性）。

检验 A：floor 边的 ΔW 符号分布（若几乎全同向，说明是全局衰减不对称）
检验 B：逐细胞把基因表达对 log10(nCount) 做线性回归残差化后，重算 fold
口径其余部分同 feas_v5 / run_w3_ec_robustness.py。只读，不写稿件。
"""
import os, csv, gzip, itertools, time, json
from collections import defaultdict
import numpy as np

ROOT = r"C:/D/workbuddy/科研/虚拟敲除/gate1"
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
DET_MIN = 0.01
NRAND = int(os.environ.get("NRAND", "6"))
STRATA = os.environ.get("STRATA", "all,Mg").split(",")
t0 = time.time()

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
grp = defaultdict(list)
for r in libs:
    grp[(r["timepoint"], r["arm"])].append(r)
order = grp[("2d", "Sham")] + grp[("2d", "Stroke")]

edges = set()
for r in csv.DictReader(open(PRIOR, encoding="utf-8"), delimiter="\t"):
    if r["confidence"] in ("A", "B"):
        s, t = r["source"].strip(), r["target"].strip()
        if s and t and s != t:
            edges.add((s, t))
edges = sorted(edges)
needset = {g for e in edges for g in e}
need = sorted(needset)


def load_lib(row):
    d = os.path.join(DATA, row["gsm"])
    mf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    par, depth = {}, []
    with gzip.open(os.path.join(d, mf), "rt", encoding="utf-8", errors="replace") as fh:
        for m in csv.DictReader(fh):
            par[m[""]] = m.get("parent") or "NA"
            depth.append(float(m["nCount_RNA"]))
    rows, bc, first = [], None, True
    with gzip.open(os.path.join(d, cf), "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            i = line.find(",")
            if i < 0:
                continue
            nm = line[:i].strip().strip('"')
            if first:
                bc = [b.strip().strip('"') for b in line[i + 1:].strip().split(",")]
                first = False
                continue
            if nm not in needset:
                continue
            v = np.fromstring(line[i + 1:].replace('"', ''), sep=",")
            if v.size == len(bc):
                rows.append((nm, v.astype(np.float32)))
    return {nm: v for nm, v in rows}, len(bc), np.array([par.get(b, "NA") for b in bc]), np.array(depth)


mats, ncell, PAR, DEP, = [], [], [], []
for r in order:
    dd, n, pa, de = load_lib(r)
    mats.append(dd); ncell.append(n); PAR.append(pa); DEP.append(de)
print("[%.1fs] loaded" % (time.time() - t0))

gcommon = [g for g in need if all(g in m for m in mats)]
gi = {g: i for i, g in enumerate(gcommon)}
G = len(gcommon)
X = np.zeros((G, sum(ncell)), np.float32)
DEPTH = np.zeros(sum(ncell))
for k, m in enumerate(mats):
    off = sum(ncell[:k])
    X[:, off:off + ncell[k]] = np.vstack([m[g] for g in gcommon])
    DEPTH[off:off + ncell[k]] = DEP[k]
del mats
# 逐细胞深度残差化：y_g = X_g - (a_g + b_g * log10(nCount))
LC = np.log10(np.maximum(DEPTH, 1.0)).astype(np.float64)
Xr = np.empty_like(X)
for k in range(len(ncell)):
    off = sum(ncell[:k]); sl = slice(off, off + ncell[k])
    c = LC[sl]; c0 = c - c.mean(); sxx = float(c0 @ c0)
    seg = X[:, sl].astype(np.float64)
    if sxx <= 1e-9:
        Xr[:, sl] = seg
        continue
    sxy = seg @ c0
    b = sxy / sxx
    a = seg.mean(1) - b * c.mean()
    Xr[:, sl] = (seg - (a[:, None] + (b[:, None] * c[None, :]))).astype(np.float32)
print("[%.1fs] depth-residualised (%d genes x %d cells)" % (time.time() - t0, G, X.shape[1]))

AO = [(gi[s], gi[t]) for s, t in edges if s in gi and t in gi]
M = np.zeros((70, 8))
for ci, c in enumerate(itertools.combinations(range(8), 4)):
    M[ci, list(c)] = 1


def core(Xsrc, pairs, masks, mindet):
    est = [(i, j) for i, j in pairs if mindet[i] >= DET_MIN and mindet[j] >= DET_MIN]
    ti = np.array([p[0] for p in est]); tj = np.array([p[1] for p in est])
    E = len(est)
    offs, o = [], 0
    for k in range(8):
        offs.append(o + np.where(masks[k])[0]); o += ncell[k]
    S = np.zeros((E, 8, 6), np.float64)
    for k, idx in enumerate(offs):
        A = Xsrc[np.ix_(ti, idx)]; B = Xsrc[np.ix_(tj, idx)]
        S[:, k, 0] = len(idx)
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
    z = np.arctanh(r)
    obs = np.nanmean(z[:, 4:], 1) - np.nanmean(z[:, :4], 1)
    tot = np.nansum(z, 1)
    sumA = np.where(np.isnan(z), 0.0, z) @ M.T
    dW = (tot[:, None] - sumA) / 4 - sumA / 4
    p = (np.abs(dW) >= np.abs(obs)[:, None] - 1e-12).sum(1) / 70
    k = int((np.abs(p - 2 / 70) < 1e-9).sum())
    exp = 2 * r.shape[0] / 70
    floor = np.abs(p - 2 / 70) < 1e-9
    return dict(E=r.shape[0], floor=k, exp=round(exp, 1), fold=round(k / exp, 3),
                pos_frac=round(float((obs[floor] > 0).mean()), 3) if k else None,
                med_obs_floor=round(float(np.median(np.abs(obs[floor]))), 3) if k else None)


for name in STRATA:
    keep = (lambda p: np.ones_like(p, bool)) if name == "all" else (lambda p: p == name)
    masks = [keep(PAR[k]) for k in range(8)]
    print("\n== %s | cells %s" % (name, [int(m.sum()) for m in masks]))
    for tag, Xsrc in (("raw counts", X), ("depth-resid", Xr)):
        det = np.zeros((G, 8), np.float32)
        for k in range(8):
            off = sum(ncell[:k]); seg = X[:, off:off + ncell[k]][:, masks[k]]
            det[:, k] = (seg > 0).mean(1)
        mindet = det.min(1)
        est_real = [(i, j) for i, j in AO if mindet[i] >= DET_MIN and mindet[j] >= DET_MIN]
        real = core(Xsrc, AO, masks, mindet)
        bins = np.digitize(mindet, [0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75])
        pool = defaultdict(list)
        for g_, b in enumerate(bins):
            if mindet[g_] >= DET_MIN:
                pool[b].append(g_)
        rng = np.random.default_rng(2026)
        rf = []
        for rep in range(NRAND):
            rp, seen = [], set()
            for i, j in est_real:
                cand = pool[bins[j]]
                for _ in range(40):
                    pick = int(cand[rng.integers(len(cand))])
                    if pick != i and (i, pick) not in seen:
                        break
                seen.add((i, pick))
                rp.append((i, pick))
            d = core(Xsrc, rp, masks, mindet)
            rf.append(d["fold"])
        print("%-12s REAL %.2fx (floor %d, %.0f%% pos) | rand %.2f-%.2f mean %.2f | emp_p=%.3f (n=%d, exceed=%d)"
              % (tag, real["fold"], real["floor"], 100 * (real["pos_frac"] or 0),
                 min(rf), max(rf), float(np.mean(rf)),
                 (1 + sum(1 for x in rf if x >= real["fold"])) / (1 + len(rf)),
                 len(rf), sum(1 for x in rf if x >= real["fold"])))
    print("   [%.0fs]" % (time.time() - t0))
print("\nelapsed %.0fs" % (time.time() - t0))
