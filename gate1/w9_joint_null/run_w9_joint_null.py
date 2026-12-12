#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
[已失效] 基因行索引错位，见 缺陷报告_索引错位_2026-12-11.md；修正版见 run_w10_fixed.py
W9 —— 边集富集的联合零分布（精确置换零分布，替换二项检验）
规则见 W9_FROZEN_RULES.md（R1..R7）；加载与充分统计量继承 W3 实现，不改口径。
"""
import os, csv, gzip, itertools
import numpy as np
from scipy.stats import binom

BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
MIN_CELLS = 50           # W3-R1 / W9-R4
DET_MAIN = 0.01          # W3-R2 / W9-R4
CHUNK = 800
TOL = 1e-12

# ---------- 边集（与 W3 逐字一致） ----------
edges = []
for r in csv.DictReader(open(PRIOR, encoding="utf-8"), delimiter="\t"):
    if r["confidence"] in ("A", "B"):
        s, t = r["source"].strip(), r["target"].strip()
        if s and t and s != t:
            edges.append((s, t))
edges = sorted(set(edges))
need = sorted({g for e in edges for g in e}); needset = set(need)
print(f"prior edges (A+B, non-self) = {len(edges)}, unique genes = {len(need)}")

# ---------- 库（4 sham 先，4 stroke 后） ----------
libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
sel = [r for r in libs if (r["timepoint"], r["arm"]) in (("2d", "Sham"), ("2d", "Stroke"))]
sel = [r for r in sel if r["arm"] == "Sham"] + [r for r in sel if r["arm"] == "Stroke"]
NA = sum(1 for r in sel if r["arm"] == "Sham"); NL = len(sel)
print("libraries:", [(r["gsm"], r["arm"], r["study_ident"]) for r in sel], "na =", NA)


def load(row):
    d = os.path.join(DATA, row["gsm"])
    mf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    par, sub = {}, {}
    with gzip.open(os.path.join(d, mf), "rt", encoding="utf-8", errors="replace") as fh:
        for m in csv.DictReader(fh):
            par[m[""]] = m.get("parent") or "NA"
            sub[m[""]] = m.get("sub.celltype") or "NA"
    rows = []; bc = None; first = True
    with gzip.open(os.path.join(d, cf), "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            i = line.find(",")
            if i < 0: continue
            nm = line[:i].strip().strip('"')
            if first:
                bc = [b.strip().strip('"') for b in line[i + 1:].strip().split(",")]
                first = False; continue
            if nm not in needset: continue
            v = np.fromstring(line[i + 1:].replace('"', ''), sep=",")
            if v.size == len(bc): rows.append((nm, v.astype(np.float32)))
    return {"gsm": row["gsm"],
            "genes": [g for g, _ in rows],
            "X": np.vstack([v for _, v in rows]) if rows else None,
            "par": np.array([par.get(b, "NA") for b in bc]),
            "sub": np.array([sub.get(b, "NA") for b in bc])}


print("loading ...")
L = [load(r) for r in sel]
genes = sorted(set.intersection(*[set(x["genes"]) for x in L]))
gi = {g: i for i, g in enumerate(genes)}
present = [(s, t) for s, t in edges if s in gi and t in gi]
src = np.array([gi[s] for s, _ in present])
tgt = np.array([gi[t] for _, t in present])
E = len(src)
print(f"genes in all libs = {len(genes)}, edges with both genes present = {E}")

STRATA = {
    "all": lambda p, s: np.ones_like(p, bool),
    "EC": lambda p, s: p == "EC",
    "EC1": lambda p, s: s == "EC1",
    "Mg": lambda p, s: p == "Mg",
}

STAT = {}
print("computing sufficient statistics ...")
for k, x in enumerate(L):
    X = x["X"]
    for name, fn in STRATA.items():
        m = fn(x["par"], x["sub"])
        n = int(m.sum())
        if n < MIN_CELLS:
            STAT[(k, name)] = dict(skip=f"n={n}<{MIN_CELLS}")
            continue
        Xs = X[:, m]; nn = float(n)
        sx = Xs.sum(1, dtype=np.float64); sxx = (Xs * Xs).sum(1, dtype=np.float64)
        det = (Xs > 0).sum(1) / nn
        sxy = np.zeros(E, dtype=np.float64)
        for st in range(0, E, CHUNK):
            sl = slice(st, st + CHUNK)
            sxy[st:st + len(src[sl])] = (Xs[src[sl]] * Xs[tgt[sl]]).sum(1, dtype=np.float64)
        STAT[(k, name)] = dict(n=nn, sx=sx, sxx=sxx, sxy=sxy, det=det)


def dW_matrix(stratum, thr, sub_idx):
    """返回 (可估计边数 E_ok, n_perm) 的 dW 矩阵，以及第 0 列是否为真实分配的信息"""
    na = sum(1 for i in sub_idx if i < NA); nb = len(sub_idx) - na
    pairs = list(itertools.combinations(range(len(sub_idx)), na))
    sts = [STAT[(i, stratum)] for i in sub_idx]
    if any("skip" in s for s in sts):
        return None
    ok = np.ones(E, bool)
    for s in sts:
        ok &= (s["det"][src] >= thr) & (s["det"][tgt] >= thr)
    if ok.sum() < 50:
        return None
    r = np.zeros((int(ok.sum()), len(sts)))
    for j, s in enumerate(sts):
        n = s["n"]; a = s["sx"][src[ok]]; b = s["sx"][tgt[ok]]
        aa = s["sxx"][src[ok]]; bb = s["sxx"][tgt[ok]]; ab = s["sxy"][ok]
        num = n * ab - a * b
        den = np.sqrt((n * aa - a * a) * (n * bb - b * b))
        with np.errstate(invalid="ignore", divide="ignore"):
            r[:, j] = num / den
    r = np.clip(r, -0.999, 0.999)
    good = np.isfinite(r).all(1); r = r[good]
    if r.shape[0] < 50:
        return None
    z = np.arctanh(r); tot = z.sum(1)
    M = np.array([[1 if i in c else 0 for i in range(len(sts))] for c in pairs])
    dW = (tot[:, None] - 2 * (z @ M.T)) / na if na == nb else \
         (tot[:, None] - (z @ M.T)) / nb - (z @ M.T) / na
    # 真实分配的列：sham 取前 na 个下标
    true_set = tuple(range(na))
    s_obs = pairs.index(true_set)
    return dict(dW=dW, s_obs=s_obs, na=na, nb=nb, n_perm=len(pairs),
                E_ok=int(r.shape[0]), obs_pred=z[:, na:].mean(1) - z[:, :na].mean(1))


def joint_null(stratum, thr):
    sub_idx = list(range(NL))
    D = dW_matrix(stratum, thr, sub_idx)
    if D is None:
        print(f"{stratum}: 不可估，跳过"); return None
    dW = D["dW"]; s_obs = D["s_obs"]; n_perm = D["n_perm"]
    # 自检 1：第 s_obs 列必须等于真实统计量
    drift = float(np.abs(dW[:, s_obs] - D["obs_pred"]).max())
    C = np.abs(dW)
    # 每条边在每种分配下的 p（以该分配为"观测"）
    cnt = np.empty_like(C, dtype=np.int16)
    for s in range(n_perm):
        cnt[:, s] = (C >= C[:, s:s + 1] - TOL).sum(1)
    k_s = (cnt <= 2).sum(0).astype(int)          # pmin = 2/70 → 计数 ≤ 2
    k_obs = int(k_s[s_obs])
    # 自检 2：用 W3 原式复算 k_obs
    p_obs = (C >= C[:, s_obs:s_obs + 1] - TOL).sum(1) / n_perm
    k_obs_recompute = int((p_obs <= 2.0 / n_perm + 1e-9).sum())
    p_joint = float((k_s >= k_obs).sum() / n_perm)
    E_ok = D["E_ok"]; pmin = 2.0 / n_perm
    return dict(stratum=stratum, thr=thr, na=D["na"], nb=D["nb"], n_perm=n_perm,
                E=E_ok, k_obs=k_obs, k_check=k_obs_recompute, drift=drift,
                null_min=int(k_s.min()), null_q25=float(np.percentile(k_s, 25)),
                null_med=float(np.median(k_s)), null_q75=float(np.percentile(k_s, 75)),
                null_max=int(k_s.max()), null_mean=round(float(k_s.mean()), 2),
                null_sd=round(float(k_s.std(ddof=1)), 2),
                expected_binom=round(E_ok * pmin, 2),
                xfold_obs=round(k_obs / (E_ok * pmin), 2),
                xfold_nullmean=round(k_obs / max(k_s.mean(), 1e-9), 2),
                p_joint=p_joint, p_joint_txt=f"{p_joint:.3f}",
                n_ge=int((k_s >= k_obs).sum()),
                p_binom_old=f"{binom.sf(k_obs - 1, E_ok, pmin):.2e}",
                k_dist=k_s.tolist())


print("\n==== 联合零分布 ====")
res = []
for name in ("EC1", "EC", "Mg", "all"):            # EC1 主，其余敏感性
    o = joint_null(name, DET_MAIN)
    if o is None: continue
    res.append(o)
    print(f"{name:4} E={o['E']:5} k_obs={o['k_obs']:4} (复算 {o['k_check']}, 漂移 {o['drift']:.2e}) "
          f"null[min/med/max]={o['null_min']}/{o['null_med']:.0f}/{o['null_max']} "
          f"mean={o['null_mean']} sd={o['null_sd']} | expected_binom={o['expected_binom']} "
          f"x={o['xfold_obs']} | p_joint={o['p_joint']:.3f} (≥k_obs 的分配数 {o['n_ge']}) "
          f"| p_binom_old={o['p_binom_old']}")

# ---------- 输出 ----------
KEY = ["stratum", "thr", "na", "nb", "n_perm", "E", "k_obs", "k_check", "drift",
       "null_min", "null_q25", "null_med", "null_q75", "null_max", "null_mean", "null_sd",
       "expected_binom", "xfold_obs", "xfold_nullmean", "n_ge", "p_joint", "p_binom_old"]
with open(os.path.join(BASE, "W9_joint_null.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=KEY, extrasaction="ignore"); w.writeheader()
    for o in res: w.writerow(o)

with open(os.path.join(BASE, "W9_k_distribution.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["stratum"] + [f"assign_{i}" for i in range(1, 71)])
    for o in res: w.writerow([o["stratum"]] + o["k_dist"])

print("\n已写 W9_joint_null.csv / W9_k_distribution.csv")
