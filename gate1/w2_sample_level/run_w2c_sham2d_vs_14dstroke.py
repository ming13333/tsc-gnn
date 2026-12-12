#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""W2c —— 队列内 4v4 的 sham→14 d 对照（2 d sham vs 14 d stroke）。

用途：W11 §八-1 的第二半。`_flagship_audit_full.csv` 里 sham→14 d 的 36 条显著边
来自**跨队列拼接**（GSE174574 sham 对 GSE225948 14 d），无法在同一队列内复现。
但 GSE225948 本身有 4 个 2 d sham 库与 4 个 14 d stroke 库，构成一个真实的 4v4，
正是该拼接对比的队列内对应物（时间与损伤演化仍不可分，但与批次可分）。

规则与 W2 完全一致（FROZEN_RULES R1–R10）：库为独立单位、DoRothEA A/B 先验、
逐库 ≥1 % 检出、Fisher-z 等权组均值、C(8,4)=70 精确置换。
"""
import os, csv, gzip, itertools, math
import numpy as np
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
DET_MIN = 0.01
MIN_CELLS = 50

edges = []
for r in csv.DictReader(open(PRIOR, encoding="utf-8"), delimiter="\t"):
    if r["confidence"] in ("A", "B"):
        s, t = r["source"].strip(), r["target"].strip()
        if s and t and s != t:
            edges.append((s, t))
edges = sorted(set(edges))
need = {g for e in edges for g in e}

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
A = [r for r in libs if (r["timepoint"], r["arm"]) == ("2d", "Sham")]
B = [r for r in libs if (r["timepoint"], r["arm"]) == ("14d", "Stroke")]
print(f"4v4: 2d sham n={len(A)}  vs  14d stroke n={len(B)}")


def load(row):
    d = os.path.join(DATA, row["gsm"])
    mf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    par, sub = {}, {}
    with gzip.open(os.path.join(d, mf), "rt", encoding="utf-8", errors="replace") as fh:
        for m in csv.DictReader(fh):
            par[m[""]] = m.get("parent") or "NA"
            sub[m[""]] = m.get("sub.celltype") or "NA"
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
            if nm not in need:
                continue
            v = np.fromstring(line[i + 1:].replace('"', ''), sep=",")
            if v.size == len(bc):
                rows.append((nm, v.astype(np.float32)))
    return dict(gsm=row["gsm"], genes=[g for g, _ in rows],
                X=np.vstack([v for _, v in rows]),
                par=np.array([par.get(b, "NA") for b in bc]),
                sub=np.array([sub.get(b, "NA") for b in bc]))


print("loading 8 libraries ...")
L = [load(r) for r in (A + B)]
for mi in L:
    print("  ", mi["gsm"], mi["X"].shape)
orders = [m["genes"] for m in L]
assert all(o == orders[0] for o in orders[1:]), "库间基因顺序不一致"
genes = orders[0]
pos = {g: i for i, g in enumerate(genes)}
present = [(s, t) for s, t in edges if s in pos and t in pos]
E = len(present)
src = np.array([pos[s] for s, _ in present])
tgt = np.array([pos[t] for _, t in present])
print(f"prior edges={len(edges)} both present={E}")

STRATA = {"all": lambda p, s: np.ones_like(p, bool),
          "Mg": lambda p, s: p == "Mg",
          "EC": lambda p, s: p == "EC"}
STAT = {}
for k, mi in enumerate(L):
    X = mi["X"]
    for name, fn in STRATA.items():
        m = fn(mi["par"], mi["sub"])
        n = int(m.sum())
        if n < MIN_CELLS:
            STAT[(k, name)] = dict(skip=n)
            print(f"  [skip] {mi['gsm']} {name} n={n}")
            continue
        Xs = X[:, m]
        nn = float(n)
        sx = Xs.sum(1, dtype=np.float64)
        sxx = (Xs * Xs).sum(1, dtype=np.float64)
        det = (Xs > 0).sum(1) / nn
        sxy = np.zeros(E)
        CH = 800
        for st in range(0, E, CH):
            sl = slice(st, st + CH)
            sxy[st:st + len(src[sl])] = (Xs[src[sl]] * Xs[tgt[sl]]).sum(1, dtype=np.float64)
        STAT[(k, name)] = dict(n=nn, sx=sx, sxx=sxx, sxy=sxy, det=det)
        del Xs

na = len(A); nb = len(B); nl = na + nb
pairs = list(itertools.combinations(range(nl), na))
M = np.array([[1 if i in c else 0 for i in range(nl)] for c in pairs])
TOL = 1e-12


def bh(pv):
    pv = np.asarray(pv, float); m = len(pv); o = np.argsort(pv)
    q = np.empty(m); prev = 1.0
    for i in range(m - 1, -1, -1):
        prev = min(prev, pv[o[i]] * m / (i + 1)); q[o[i]] = prev
    return q


def spearman(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 5:
        return float("nan")
    ra = np.argsort(np.argsort(a[ok])); rb = np.argsort(np.argsort(b[ok]))
    return float(np.corrcoef(ra, rb)[0, 1])


def run(stratum):
    sts = [STAT[(i, stratum)] for i in range(nl)]
    if any("skip" in s for s in sts):
        return None
    ok = np.ones(E, bool)
    for s in sts:
        ok &= (s["det"][src] >= DET_MIN) & (s["det"][tgt] >= DET_MIN)
    idx = np.where(ok)[0]
    r = np.zeros((len(idx), nl))
    for j, s in enumerate(sts):
        n = s["n"]; a = s["sx"][src[idx]]; b = s["sx"][tgt[idx]]
        aa = s["sxx"][src[idx]]; bb = s["sxx"][tgt[idx]]; ab = s["sxy"][idx]
        num = n * ab - a * b
        den = np.sqrt((n * aa - a * a) * (n * bb - b * b))
        with np.errstate(invalid="ignore", divide="ignore"):
            r[:, j] = num / den
    r = np.clip(r, -0.999, 0.999)
    good = np.isfinite(r).all(1)
    r = r[good]; idx = idx[good]
    z = np.arctanh(r); tot = z.sum(1)
    obs = z[:, na:].mean(1) - z[:, :na].mean(1)
    sumA = z @ M.T
    dW = (tot[:, None] - sumA) / nb - sumA / na
    C = np.abs(dW)
    cnt = np.empty_like(C, dtype=np.int16)
    for s in range(len(pairs)):
        cnt[:, s] = (C >= C[:, s:s + 1] - TOL).sum(1)
    k = (cnt <= 2).sum(0).astype(int)
    p = (np.abs(dW) >= np.abs(obs)[:, None] - TOL).sum(1) / len(pairs)
    pmin = 2 / len(pairs)
    s_obs = pairs.index(tuple(range(na)))
    assert np.abs(dW[:, s_obs] - obs).max() < 1e-9
    k_obs = int(k[s_obs])
    ks = np.sort(k)
    indep_sd = float(np.sqrt(len(idx) * pmin * (1 - pmin)))

    # ── 池化细胞级对照（与 W2 同一口径：同一批库拼接、原始 Pearson、Fisher-z）
    # 仅用于量化"细胞级零假设把证据放大多少"，不用于推断；同时给出排序一致性 ρ。
    sd, td = src[idx], tgt[idx]

    def arm_pool(jl):
        n = float(sum(sts[j]["n"] for j in jl))
        sx = np.sum([sts[j]["sx"][sd] for j in jl], 0)
        sy = np.sum([sts[j]["sx"][td] for j in jl], 0)
        sxx = np.sum([sts[j]["sxx"][sd] for j in jl], 0)
        syy = np.sum([sts[j]["sxx"][td] for j in jl], 0)
        sxy = np.sum([sts[j]["sxy"][idx] for j in jl], 0)
        num = n * sxy - sx * sy
        den = np.sqrt((n * sxx - sx * sx) * (n * syy - sy * sy))
        with np.errstate(invalid="ignore", divide="ignore"):
            r = np.clip(num / den, -0.999, 0.999)
        return r, n

    rpA, ncA = arm_pool(list(range(na)))
    rpB, ncB = arm_pool(list(range(na, nl)))
    dWp = np.arctanh(rpB) - np.arctanh(rpA)
    with np.errstate(invalid="ignore", divide="ignore"):
        se_c = np.sqrt(1.0 / (ncA - 3) + 1.0 / (ncB - 3))
        zc = dWp / se_c
    p_cell = np.array([math.erfc(abs(v) / math.sqrt(2)) for v in zc])
    q_cell = bh(p_cell)
    rho = spearman(dWp, obs)

    out = dict(stratum=stratum, E=len(idx), k_obs=k_obs,
               null_mean=round(float(k.mean()), 2), null_sd=round(float(k.std(ddof=1)), 2),
               null_median=round(float(np.median(k)), 1),
               null_q90=round(float(np.percentile(k, 90)), 1),
               indep_sd=round(indep_sd, 2),
               sd_ratio=round(float(k.std(ddof=1)) / indep_sd, 2),
               null_min=int(ks[0]), null_max=int(ks[-1]),
               second=int(ks[-3]) if k_obs == ks[-1] else int(ks[-1]),
               expected=round(len(idx) * pmin, 2),
               xfold=round(k_obs / (len(idx) * pmin), 2),
               p_joint=float((k >= k_obs).sum() / len(pairs)), n_ge=int((k >= k_obs).sum()))
    return out, idx, p, obs, dWp, p_cell, q_cell, rho


print("\n=== 队列内 sham(2d) vs stroke(14d)，4v4 ===")
rows = []
for name in ("all", "EC", "Mg"):
    res = run(name)
    if res is None:
        print(name, "skip")
        continue
    o, idx, p, obs, dWp, p_cell, q_cell, rho = res
    rows.append(o)
    q = bh(p)
    o["n_floor"] = int((p <= 2 / 70 + 1e-9).sum())
    o["q_min"] = round(float(q.min()), 3)
    o["n_q05"] = int((q < 0.05).sum())
    o["n_p_lt_0p1"] = int((p < 0.1).sum())
    o["n_cell_q05"] = int((q_cell < 0.05).sum())
    o["q_cell_min"] = round(float(q_cell.min()), 4)
    o["rho_pool_vs_lib"] = round(rho, 3)
    print(f"{name:4} E={o['E']:5} k_obs={o['k_obs']:4} exp={o['expected']:7} x={o['xfold']:5} "
          f"p_joint={o['p_joint']:.3f} (n_ge={o['n_ge']}) 次高={o['second']:4} "
          f"sd={o['null_sd']}(indep {o['indep_sd']}, x{o['sd_ratio']}) | "
          f"per-edge: floor={o['n_floor']} q<0.05={o['n_q05']} q_min={o['q_min']}")
    print(f"     细胞级对照: q<0.05 = {o['n_cell_q05']}/{o['E']} "
          f"({100*o['n_cell_q05']/o['E']:.1f} %), q_min={o['q_cell_min']} "
          f"| 排序 ρ(库级 vs 池化) = {o['rho_pool_vs_lib']:.3f}")
    if name == "all":
        keep = idx
        pw = p
        obsw = obs
        poolw = dWp
        pcellw = p_cell
        qcellw = q_cell

with open(os.path.join(BASE, "W2c_summary.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader()
    for o in rows:
        w.writerow(o)

with open(os.path.join(BASE, "W2c_edges_sham2d_vs_14dstroke.csv"), "w", newline="",
          encoding="utf-8-sig") as f:
    hdr = ["source", "target", "delta_W_r", "delta_W_z", "delta_W_pool_r",
           "p_exact_70", "p_cell", "q_cell"]
    w = csv.DictWriter(f, fieldnames=hdr); w.writeheader()
    for j, i in enumerate(keep):
        s, t = present[i]
        w.writerow(dict(source=s, target=t, delta_W_r=round(math.tanh(obsw[j]), 6),
                        delta_W_z=round(float(obsw[j]), 6),
                        delta_W_pool_r=round(float(poolw[j]), 6),
                        p_exact_70=round(float(pw[j]), 6),
                        p_cell=round(float(pcellw[j]), 6),
                        q_cell=round(float(qcellw[j]), 6)))
print("\nwritten W2c_summary.csv / W2c_edges_sham2d_vs_14dstroke.csv")
