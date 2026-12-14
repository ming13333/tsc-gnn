# -*- coding: utf-8 -*-
"""第 2 条预实验 · 分层版：在微胶质(Mg)与内皮(EC)分层内，检验边集超额是否有先验特异性。

口径严格照搬 run_w2_by_celltype.py 与 run_w2_sample_level.py：
  原始 counts（不归一化）、DoRothEA A+B、逐库 Pearson -> Fisher-z -> 4 库均值差、
  C(8,4)=70 分配、pmin=2/70、检出率阈值 0.01、每库最少 150 细胞。
只读，不写稿件。
"""
import os, csv, gzip, itertools, time, json
from collections import defaultdict
import numpy as np

ROOT = r"C:/D/workbuddy/科研/虚拟敲除/gate1"
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
DET_MIN = 0.01
MIN_CELLS = int(os.environ.get("MIN_CELLS", "50"))   # W3-R1 与 run_w3_ec_robustness.py 一致
NRAND = int(os.environ.get("NRAND", "8"))
NSHUF = int(os.environ.get("NSHUF", "4"))
STRATA = os.environ.get("STRATA", "all,Mg,EC,EC_sub").split(",")
t0 = time.time()

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
grp = defaultdict(list)
for r in libs:
    grp[(r["timepoint"], r["arm"])].append(r)
LA, LB = grp[("2d", "Sham")], grp[("2d", "Stroke")]
order = LA + LB
print("libraries: sham %d vs stroke %d" % (len(LA), len(LB)))

edges = set()
with open(PRIOR, encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        if r["confidence"] in ("A", "B"):
            s, t = r["source"].strip(), r["target"].strip()
            if s and t and s != t:
                edges.add((s, t))
edges = sorted(edges)
need = sorted({g for e in edges for g in e})
needset = set(need)
print("A+B edges %d | unique genes %d" % (len(edges), len(need)))


def load_lib(row):
    """返回 {gene: counts}, n_cells, parent(每细胞), sub(每细胞)"""
    d = os.path.join(DATA, row["gsm"])
    mf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    par, sub = {}, {}
    with gzip.open(os.path.join(d, mf), "rt", encoding="utf-8", errors="replace") as fh:
        for m in csv.DictReader(fh):
            bc = m[""]
            par[bc] = m.get("parent") or "NA"
            sub[bc] = m.get("sub.celltype") or m.get("sub") or "NA"
    rows, barcodes, first = [], None, True
    with gzip.open(os.path.join(d, cf), "rt", encoding="utf-8", errors="replace") as fh:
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
    return ({nm: v for nm, v in rows}, len(barcodes),
            np.array([par.get(b, "NA") for b in barcodes]),
            np.array([sub.get(b, "NA") for b in barcodes]))


mats, ncell, PAR, SUB = [], [], [], []
t1 = time.time()
for r in order:
    dd, n, pa, sb = load_lib(r)
    mats.append(dd); ncell.append(n); PAR.append(pa); SUB.append(sb)
print("[%.1fs] 8 libraries loaded (%d cells)" % (time.time() - t1, sum(ncell)))

gcommon = [g for g in need if all(g in m for m in mats)]
print("genes present in all 8 libraries: %d / %d" % (len(gcommon), len(need)))
gi = {g: i for i, g in enumerate(gcommon)}
G = len(gcommon)
X = np.zeros((G, sum(ncell)), np.float32)
for k, m in enumerate(mats):
    off = sum(ncell[:k])
    X[:, off:off + ncell[k]] = np.vstack([m[g] for g in gcommon])
del mats
print("[%.1fs] stacked X %s (%.0f MB)" % (time.time() - t1, X.shape, X.nbytes / 1e6))

AO = [(gi[s], gi[t]) for s, t in edges if s in gi and t in gi]
print("A+B edges in common gene space: %d / %d" % (len(AO), len(edges)))

M = np.zeros((70, 8))
combos = list(itertools.combinations(range(8), 4))
for ci, c in enumerate(combos):
    M[ci, list(c)] = 1


def evaluate(pairs, Xs, mindet, tag):
    """Xs: 每个库的 (G, n_k) 子矩阵；mindet: 分层内最小检出率"""
    est = [(i, j) for i, j in pairs if mindet[i] >= DET_MIN and mindet[j] >= DET_MIN]
    if len(est) < 50:
        return None
    ti = np.array([p[0] for p in est]); tj = np.array([p[1] for p in est])
    E = len(est); NL = len(Xs)
    S = np.zeros((E, NL, 6), np.float64)
    for k, seg in enumerate(Xs):
        A = seg[ti]; B = seg[tj]
        S[:, k, 0] = seg.shape[1]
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
    return dict(tag=tag, E=Ef, floor=k2, exp=round(exp, 1),
                fold=round(k2 / exp, 3), cells="/".join(str(s.shape[1]) for s in Xs))


def run_stratum(name, keep_fn):
    """keep_fn(parent_arr, sub_arr) -> bool mask per library"""
    masks = [keep_fn(PAR[k], SUB[k]) for k in range(8)]
    counts = [int(m.sum()) for m in masks]
    if min(counts) < MIN_CELLS:
        print("\n== %s: SKIP (每库最少 %d 细胞, 实为 %s)" % (name, MIN_CELLS, counts))
        return {"stratum": name, "status": "skip"}
    # 每库子矩阵（一次性构造，后续所有边集复用）
    Xs, off = [], 0
    for k in range(8):
        full = X[:, off:off + ncell[k]]
        Xs.append(np.ascontiguousarray(full[:, masks[k]]))
        off += ncell[k]
    NL = 8
    det = np.zeros((G, NL), np.float32)
    for k, seg in enumerate(Xs):
        det[:, k] = (seg > 0).mean(1)
    mindet = det.min(1)

    est_real = [(i, j) for i, j in AO if mindet[i] >= DET_MIN and mindet[j] >= DET_MIN]
    outdeg = defaultdict(int)
    for i, j in AO:
        outdeg[i] += 1

    bins = np.digitize(mindet, [0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75])
    pool = defaultdict(list)
    for g_, b in enumerate(bins):
        if mindet[g_] >= DET_MIN:
            pool[b].append(g_)

    print("\n== %s | cells/lib %s | estimable edges %d" % (name, counts, len(est_real)))
    res = [evaluate(AO, Xs, mindet, name + ":real")]

    rng = np.random.default_rng(2026)
    for rep in range(NRAND):
        rp, seen = [], set()
        for i, j in est_real:
            b = bins[j]
            cand = pool[b]
            for _ in range(40):
                pick = int(cand[rng.integers(len(cand))])
                if pick != i and (i, pick) not in seen:
                    break
            seen.add((i, pick))
            rp.append((i, pick))
        res.append(evaluate(rp, Xs, mindet, "rand%d" % (rep + 1)))

    srcs = np.array([i for i, j in est_real]); tgts = np.array([j for i, j in est_real])
    for rep in range(NSHUF):
        perm = rng.permutation(len(srcs))
        rp = list(zip(srcs[perm], tgts))
        res.append(evaluate(rp, Xs, mindet, "shufPair%d" % (rep + 1)))

    real = res[0]
    rnd = [d for d in res[1:1 + NRAND] if d]
    shf = [d for d in res[1 + NRAND:] if d]
    out = {"stratum": name, "status": "ok", "cells": counts,
           "E": real["E"], "floor": real["floor"], "exp": real["exp"], "fold": real["fold"],
           "rand_folds": [d["fold"] for d in rnd],
           "shuf_folds": [d["fold"] for d in shf]}
    if rnd:
        allr = sorted(d["fold"] for d in rnd)
        out["rand_min"] = allr[0]; out["rand_max"] = allr[-1]
        out["rand_mean"] = round(float(np.mean(allr)), 3)
        out["rand_median"] = allr[len(allr) // 2]
        out["emp_p"] = round(sum(1 for x in allr if x >= real["fold"]) / len(allr), 3)
    if shf:
        alls = sorted(d["fold"] for d in shf)
        out["shuf_min"] = alls[0]; out["shuf_max"] = alls[-1]
        out["shuf_mean"] = round(float(np.mean(alls)), 3)

    print("%-8s edges=%d  floor=%d  exp=%.1f  REAL=%.3fx | rand %.2f-%.2f (mean %.2f) | shuf %.2f-%.2f (mean %.2f) | emp_p=%.2f"
          % (name, out["E"], out["floor"], out["exp"], out["fold"],
             out.get("rand_min", 0), out.get("rand_max", 0), out.get("rand_mean", 0),
             out.get("shuf_min", 0), out.get("shuf_max", 0), out.get("shuf_mean", 0),
             out.get("emp_p", 1.0)))
    print("   [%.0fs]" % (time.time() - t0))
    return out


SUBS = sorted({str(s) for a in SUB for s in set(a)})
print("subtype labels:", SUBS[:20])

results = []
fns = {
    "all": lambda p, s: np.ones_like(p, bool),
    "Mg": lambda p, s: p == "Mg",
    "EC": lambda p, s: p == "EC",
    "EC1": lambda p, s: s == "EC1",
    "EC1+EC4": lambda p, s: np.isin(s, ["EC1", "EC4"]),
    "MdC": lambda p, s: p == "MdC",
}
for nm in STRATA:
    if nm in fns:
        results.append(run_stratum(nm, fns[nm]))

print("\n%-6s %6s %6s %8s %9s %17s %17s %7s" %
      ("stratum", "edges", "floor", "expected", "REAL", "random(matched)", "shufPair", "emp_p"))
for o in results:
    if o.get("status") != "ok":
        print("%-6s %s" % (o["stratum"], o.get("status")))
        continue
    print("%-6s %6d %6d %8.1f %7.2fx %9.2f-%.2f (%4.2f) %9.2f-%.2f (%4.2f) %7.2f"
          % (o["stratum"], o["E"], o["floor"], o["exp"], o["fold"],
             o.get("rand_min", 0), o.get("rand_max", 0), o.get("rand_mean", 0),
             o.get("shuf_min", 0), o.get("shuf_max", 0), o.get("shuf_mean", 0),
             o.get("emp_p", 1.0)))
print("\nelapsed %.0fs" % (time.time() - t0))
json.dump(results, open(os.path.join(ROOT, "rewiring_study", "_feas_ct_random_result.json"), "w"), indent=1)
