#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""W10 —— 修正基因行索引后重算库级核心结果 + 联合零分布。

修正点：充分统计量与 X 同按“库内基因载入位”建索引，不再用 ASCII 排序位。
"""
import os, csv, gzip, itertools
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
MIN_CELLS = 50; DET = 0.01; CHUNK = 800; TOL = 1e-12

edges = []
for r in csv.DictReader(open(PRIOR, encoding="utf-8"), delimiter="\t"):
    if r["confidence"] in ("A", "B"):
        s, t = r["source"].strip(), r["target"].strip()
        if s and t and s != t: edges.append((s, t))
prior = sorted(set(edges)); need = {g for e in prior for g in e}

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"
        and (r["timepoint"], r["arm"]) in (("2d", "Sham"), ("2d", "Stroke"))]
sel = [r for r in libs if r["arm"] == "Sham"] + [r for r in libs if r["arm"] == "Stroke"]
NA = sum(1 for r in sel if r["arm"] == "Sham")


def load(row):
    d = os.path.join(DATA, row["gsm"])
    mf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    par, sub = {}, {}
    with gzip.open(os.path.join(d, mf), "rt", encoding="utf-8", errors="replace") as fh:
        for m in csv.DictReader(fh):
            par[m[""]] = m.get("parent") or "NA"; sub[m[""]] = m.get("sub.celltype") or "NA"
    rows = []; bc = None; first = True
    with gzip.open(os.path.join(d, cf), "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            i = line.find(",")
            if i < 0: continue
            nm = line[:i].strip().strip('"')
            if first:
                bc = [b.strip().strip('"') for b in line[i + 1:].strip().split(",")]
                first = False; continue
            if nm not in need: continue
            v = np.fromstring(line[i + 1:].replace('"', ''), sep=",")
            if v.size == len(bc): rows.append((nm, v.astype(np.float32)))
    return dict(gsm=row["gsm"], genes=[g for g, _ in rows],
                X=np.vstack([v for _, v in rows]),
                par=np.array([par.get(b, "NA") for b in bc]),
                sub=np.array([sub.get(b, "NA") for b in bc]))


print("loading ...")
L = [load(r) for r in sel]

# ---- 基因顺序一致性检查 ----
orders = [x["genes"] for x in L]
same = all(o == orders[0] for o in orders[1:])
print("所有库基因顺序一致:", same, "| n_genes:", len(orders[0]))
if not same:
    raise SystemExit("库间基因顺序不一致，需按基因名逐库对齐后再算")

genes = orders[0]
pos = {g: i for i, g in enumerate(genes)}
present = [(s, t) for s, t in prior if s in pos and t in pos]
E = len(present)
src = np.array([pos[s] for s, _ in present]); tgt = np.array([pos[t] for _, t in present])
print(f"prior edges = {len(prior)}, both genes present = {E}")

STRATA = {
    "all": lambda p, s: np.ones_like(p, bool),
    "EC": lambda p, s: p == "EC",
    "EC1": lambda p, s: s == "EC1",
    "EC1+EC4": lambda p, s: np.isin(s, ["EC1", "EC4"]),
    "Mg": lambda p, s: p == "Mg",
}

STAT = {}
for k, x in enumerate(L):
    X = x["X"]
    for name, fn in STRATA.items():
        m = fn(x["par"], x["sub"]); n = int(m.sum())
        if n < MIN_CELLS:
            STAT[(k, name)] = dict(skip=n); continue
        Xs = X[:, m]; nn = float(n)
        sx = Xs.sum(1, dtype=np.float64); sxx = (Xs * Xs).sum(1, dtype=np.float64)
        det = (Xs > 0).sum(1) / nn
        sxy = np.zeros(E, dtype=np.float64)
        for st in range(0, E, CHUNK):
            sl = slice(st, st + CHUNK)
            sxy[st:st + len(src[sl])] = (Xs[src[sl]] * Xs[tgt[sl]]).sum(1, dtype=np.float64)
        STAT[(k, name)] = dict(n=nn, sx=sx, sxx=sxx, sxy=sxy, det=det)


KDUMP = {}


def joint_null(stratum):
    sub_idx = list(range(len(sel)))
    na = NA; nb = len(sel) - na
    pairs = list(itertools.combinations(range(len(sel)), na))
    sts = [STAT[(i, stratum)] for i in sub_idx]
    if any("skip" in s for s in sts): return dict(status="skip(bad cells)")
    ok = np.ones(E, bool)
    for s in sts:
        ok &= (s["det"][src] >= DET) & (s["det"][tgt] >= DET)
    r = np.zeros((int(ok.sum()), len(sts)))
    for j, s in enumerate(sts):
        n = s["n"]; a = s["sx"][src[ok]]; b = s["sx"][tgt[ok]]
        aa = s["sxx"][src[ok]]; bb = s["sxx"][tgt[ok]]; ab = s["sxy"][ok]
        num = n * ab - a * b
        den = np.sqrt((n * aa - a * a) * (n * bb - b * b))
        with np.errstate(invalid="ignore", divide="ignore"):
            r[:, j] = num / den
    r = np.clip(r, -0.999, 0.999)
    r = r[np.isfinite(r).all(1)]
    z = np.arctanh(r); tot = z.sum(1)
    M = np.array([[1 if i in c else 0 for i in range(len(sts))] for c in pairs])
    dW = (tot[:, None] - 2 * (z @ M.T)) / na
    C = np.abs(dW)
    cnt = np.empty_like(C, dtype=np.int16)
    for s in range(len(pairs)):
        cnt[:, s] = (C >= C[:, s:s + 1] - TOL).sum(1)
    k = (cnt <= 2).sum(0).astype(int)
    s_obs = pairs.index(tuple(range(na)))
    obs = z[:, na:].mean(1) - z[:, :na].mean(1)
    assert np.abs(dW[:, s_obs] - obs).max() < 1e-9
    KDUMP[stratum] = np.array(k, dtype=int)
    k_obs = int(k[s_obs])
    p_joint = float((k >= k_obs).sum() / len(pairs))
    ks = np.sort(k)
    indep_sd = float(np.sqrt(r.shape[0] * (2 / len(pairs)) * (1 - 2 / len(pairs))))
    # 零分布右偏（少数分配把两类库彻底分开），中位数与分位数比 sd 更能描述形态
    return dict(status="ok", E=int(r.shape[0]), k_obs=k_obs,
                null_mean=round(float(k.mean()), 2), null_sd=round(float(k.std(ddof=1)), 2),
                null_median=round(float(np.median(k)), 1),
                null_q90=round(float(np.percentile(k, 90)), 1),
                indep_sd=round(indep_sd, 2),
                sd_ratio=round(float(k.std(ddof=1)) / indep_sd, 2),
                null_min=int(ks[0]), null_max=int(ks[-1]),
                second=int(ks[-3]) if k_obs == ks[-1] else int(ks[-1]),
                expected=round(r.shape[0] * 2 / len(pairs), 2),
                xfold=round(k_obs / (r.shape[0] * 2 / len(pairs)), 2),
                p_joint=p_joint, n_ge=int((k >= k_obs).sum()))


rows = []
print("\n=== 修正索引后（W10） ===")
for name in ("EC1", "EC", "Mg", "EC1+EC4", "all"):
    o = joint_null(name)
    rows.append(dict(stratum=name, **o))
    if o.get("status") == "ok":
        print(f"{name:8} E={o['E']:5} k_obs={o['k_obs']:4} null={o['null_min']}/{o['null_mean']}/{o['null_max']} "
              f"med={o['null_median']} q90={o['null_q90']} sd={o['null_sd']:6} (indep {o['indep_sd']}, ×{o['sd_ratio']}) "
              f"x={o['xfold']:6} 次高={o['second']:4} p={o['p_joint']:.3f}")
    else:
        print(name, o)

with open(os.path.join(BASE, "W10_fixed.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader()
    for o in rows: w.writerow(o)
with open(os.path.join(BASE, "W10_k_distribution.csv"), "w", newline="", encoding="utf-8-sig") as f:
    cols = sorted(KDUMP)
    w = csv.writer(f); w.writerow(["assign_idx"] + cols)
    for i in range(len(KDUMP[cols[0]])):
        w.writerow([i] + [int(KDUMP[c][i]) for c in cols])
print("\nwritten W10_fixed.csv / W10_k_distribution.csv")
