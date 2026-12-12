#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
W3 —— EC 内结论稳健性：EC 亚型 / 检出阈值扫描 / 留一库
规则见 W3_FROZEN_RULES.md（W3-R1..R8），聚合与推断继承 W2 FROZEN_RULES.md
"""
import os, csv, gzip, itertools
import numpy as np
from scipy.stats import binom

BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
MIN_CELLS = 50           # W3-R1
DET_MAIN = 0.01          # W3-R2
CHUNK = 800

# ---------- 边集 ----------
edges = []
for r in csv.DictReader(open(PRIOR, encoding="utf-8"), delimiter="\t"):
    if r["confidence"] in ("A", "B"):
        s, t = r["source"].strip(), r["target"].strip()
        if s and t and s != t:
            edges.append((s, t))
edges = sorted(set(edges))
need = sorted({g for e in edges for g in e}); needset = set(need)
E_ALL = len(edges)
print(f"prior edges (A+B, non-self) = {E_ALL}, unique genes = {len(need)}")

# ---------- 库（4 sham 先，4 stroke 后） ----------
libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
sel = [r for r in libs if (r["timepoint"], r["arm"]) in (("2d", "Sham"), ("2d", "Stroke"))]
sel = [r for r in sel if r["arm"] == "Sham"] + [r for r in sel if r["arm"] == "Stroke"]
NA = sum(1 for r in sel if r["arm"] == "Sham"); NL = len(sel)
print("libraries:", [(r["gsm"], r["arm"]) for r in sel], "na=", NA)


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
# [FIX 2026-12-11] X 的行是库内文件序，不是 ASCII 序。
# 旧写法 sorted(set.intersection(...)) 会错位几乎所有基因（19,704 中 4,084/4,085），
# 使先验边上的相关实际算成另外两个基因。改用库内载入序，并逐库建位置表。
_orders = [x["genes"] for x in L]
assert all(o == _orders[0] for o in _orders[1:]), "库间基因顺序不一致，需逐库对齐"
genes = _orders[0]
gi = {g: i for i, g in enumerate(genes)}
present = [(s, t) for s, t in edges if s in gi and t in gi]
src = np.array([gi[s] for s, _ in present])
tgt = np.array([gi[t] for _, t in present])
E = len(src)
assert len(src) == len(tgt)
print(f"genes in all libs = {len(genes)}, edges with both genes present = {E}")

STRATA = {
    "all": lambda p, s: np.ones_like(p, bool),
    "EC": lambda p, s: p == "EC",
    "EC1": lambda p, s: s == "EC1",
    "EC4": lambda p, s: s == "EC4",
    "EC1+EC4": lambda p, s: np.isin(s, ["EC1", "EC4"]),
    "Mg": lambda p, s: p == "Mg",
    "MdC": lambda p, s: p == "MdC",
}

# ---------- 每 (库, 分层) 充分统计量 ----------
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

# ---------- 分析 ----------
def analyze(stratum, thr, sub_idx):
    """sub_idx: 库索引列表（前 na 个为 Sham）"""
    na = sum(1 for i in sub_idx if i < NA); nb = len(sub_idx) - na
    pairs = list(itertools.combinations(range(len(sub_idx)), na))
    if na < 2 or nb < 2:
        return dict(status="skip(需≥2/组)")
    sts = [STAT[(i, stratum)] for i in sub_idx]
    if any("skip" in s for s in sts):
        return dict(status="skip(某库细胞数不足)")
    ok = np.ones(E, bool)
    for s in sts:
        ok &= (s["det"][src] >= thr) & (s["det"][tgt] >= thr)
    if ok.sum() < 50:
        return dict(status=f"skip(可估计边 {int(ok.sum())}<50)")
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
        return dict(status=f"skip(有效边 {r.shape[0]}<50)")
    z = np.arctanh(r); tot = z.sum(1)
    obs = z[:, na:].mean(1) - z[:, :na].mean(1)
    M = np.array([[1 if i in c else 0 for i in range(len(sts))] for c in pairs])
    # 置换统计量必须与观测统计量同式：mean_B - mean_A（na≠nb 时不可用 (tot-2S)/na）
    dW = (tot[:, None] - 2 * (z @ M.T)) / na if na == nb else \
         (tot[:, None] - (z @ M.T)) / nb - (z @ M.T) / na
    p = (np.abs(dW) >= np.abs(obs)[:, None] - 1e-12).sum(1) / len(pairs)
    pmin = 2.0 / len(pairs); k = int((p <= pmin + 1e-9).sum())
    # 注：binom_p 仅作描述性参考（边不独立）；边集正式推断用联合置换零分布（W9/W10）。
    # 设计无关的效应量指标：完全分离计数 + |ΔW_z| 分布（不受置换分辨率影响）
    sep = int(((p <= pmin + 1e-9)).sum())
    return dict(status="ok", na=na, nb=nb, n_perm=len(pairs), E=int(p.shape[0]),
                pmin=round(pmin, 4), n_floor=k, expected=round(p.shape[0] * pmin, 2),
                xfold=round(k / (p.shape[0] * pmin), 2),
                binom_p=f"{binom.sf(k - 1, p.shape[0], pmin):.2e}",
                med_absdW=round(float(np.median(np.abs(obs))), 3),
                frac_dW_gt05=round(float((np.abs(obs) > 0.5).mean()), 3),
                cells="/".join(f"{int(STAT[(i, stratum)]['n'])}" for i in sub_idx))


ALL8 = list(range(NL))
rows = []

# 1) 分层（阈值 1%）
for name in STRATA:
    o = analyze(name, DET_MAIN, ALL8)
    rows.append(dict(test="stratum@1%", stratum=name, thr=DET_MAIN, dropped="-", **o))

# 2) 阈值扫描（EC / EC1 / Mg）
for thr in (0.005, 0.01, 0.02, 0.05, 0.10):
    o = analyze("EC", thr, ALL8)
    rows.append(dict(test="EC_threshold", stratum="EC", thr=thr, dropped="-", **o))
    o2 = analyze("EC1", thr, ALL8)
    rows.append(dict(test="EC1_threshold", stratum="EC1", thr=thr, dropped="-", **o2))
    o3 = analyze("Mg", thr, ALL8)
    rows.append(dict(test="Mg_threshold", stratum="Mg", thr=thr, dropped="-", **o3))

# 3) 留一库（EC / EC1 / Mg，阈值 1%）：单向剔 1 库（3v4，分辨率不对等）
for drop in ALL8:
    sub = [i for i in ALL8 if i != drop]
    for name in ("EC", "EC1", "Mg"):
        o = analyze(name, DET_MAIN, sub)
        rows.append(dict(test="LOO_1", stratum=name, thr=DET_MAIN,
                         dropped=L[drop]["gsm"] + "/" + sel[drop]["arm"], **o))

# 4) 对称留一：同时剔 1 sham + 1 stroke（3v3，全部 run 设计一致、分辨率相同）
sham_i = [i for i in ALL8 if i < NA]; str_i = [i for i in ALL8 if i >= NA]
for a in sham_i:
    for b in str_i:
        sub = [i for i in ALL8 if i not in (a, b)]
        for name in ("EC", "EC1", "Mg"):
            o = analyze(name, DET_MAIN, sub)
            rows.append(dict(test="LOO_2", stratum=name, thr=DET_MAIN,
                             dropped=L[a]["gsm"] + "+" + L[b]["gsm"], **o))

KEY = ["test", "stratum", "thr", "dropped", "status", "na", "nb", "n_perm", "E",
       "pmin", "n_floor", "expected", "xfold", "binom_p", "med_absdW", "frac_dW_gt05", "cells"]
with open(os.path.join(BASE, "W3_robustness.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=KEY, extrasaction="ignore"); w.writeheader()
    for o in rows: w.writerow(o)

print("\n==== 分层（1%） ====")
for o in rows[0:len(STRATA)]:
    print({k: o.get(k) for k in ("stratum", "status", "E", "n_floor", "expected", "xfold", "binom_p", "cells")})

print("\n==== 阈值扫描（EC / EC1 / Mg） ====")
for o in rows[len(STRATA):len(STRATA) + 15]:
    print(f"{o['test']:14} thr={o['thr']:.3f} {o.get('status')} E={o.get('E')} floor={o.get('n_floor')} "
          f"exp={o.get('expected')} x={o.get('xfold')} p={o.get('binom_p')}")

print("\n==== LOO_1（剔 1 库，3v4/4v3） ====")
for o in rows:
    if o["test"] != "LOO_1": continue
    print(f"{o['stratum']:4} drop={o['dropped']:24} {o.get('status')} E={o.get('E')} "
          f"floor={o.get('n_floor')} exp={o.get('expected')} x={o.get('xfold')} "
          f"med|dW|={o.get('med_absdW')} >0.5={o.get('frac_dW_gt05')}")

print("\n==== LOO_2（剔 1 sham + 1 stroke，3v3 对称） ====")
import statistics as st
for name in ("EC", "EC1", "Mg"):
    g = [o for o in rows if o["test"] == "LOO_2" and o["stratum"] == name and o.get("status") == "ok"]
    if not g: print(f"{name}: 无有效 run"); continue
    xs = [o["xfold"] for o in g]; ms = [o["med_absdW"] for o in g]
    print(f"{name:4} n_runs={len(g)} xfold min/med/max={min(xs):.2f}/{st.median(xs):.2f}/{max(xs):.2f} "
          f"med|dW| {min(ms):.3f}/{st.median(ms):.3f}/{max(ms):.3f} | "
          f"xfold<1.5 的 run 数={sum(1 for v in xs if v < 1.5)}")
    for o in sorted(g, key=lambda z: z["xfold"])[:3]:
        print(f"      最低: {o['dropped']:24} E={o['E']} floor={o['n_floor']} x={o['xfold']} p={o['binom_p']}")

# ---------- EC 亚型构成 ----------
comp = []
for k, x in enumerate(L):
    ec = x["sub"][x["par"] == "EC"]
    tot = len(x["par"]); n_ec = len(ec)
    cnt = {f"EC{i}": int((ec == f"EC{i}").sum()) for i in range(1, 10)}
    top = max(cnt, key=cnt.get)
    comp.append(dict(gsm=sel[k]["gsm"], arm=sel[k]["arm"], n_cells=tot, n_EC=n_ec,
                     frac_EC=round(n_ec / tot, 3),
                     **{c: v for c, v in cnt.items()},
                     top_subtype=top, top_frac=round(cnt[top] / max(n_ec, 1), 3)))
with open(os.path.join(BASE, "W3_EC_subtype_composition.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(comp[0].keys())); w.writeheader()
    for c in comp: w.writerow(c)

print("\n==== EC 亚型构成 ====")
for c in comp:
    print(f"{c['gsm']} {c['arm']:6} nCells={c['n_cells']:5} nEC={c['n_EC']:5} "
          f"top={c['top_subtype']}({c['top_frac']:.2f}) EC1={c['EC1']} EC2={c['EC2']} EC3={c['EC3']} EC4={c['EC4']}")
