#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""诊断 2：同一批库、同一 ΔW 定义，TF 排名在两种基因映射下是否一致。
若 Sox10 等在前者靠前、后者塌陷，则 W2 的 TF 排名也是错索引产物。"""
import os, csv, gzip, itertools
import numpy as np
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")

edges = []
for r in csv.DictReader(open(PRIOR, encoding="utf-8"), delimiter="\t"):
    if r["confidence"] in ("A", "B"):
        s, t = r["source"].strip(), r["target"].strip()
        if s and t and s != t: edges.append((s, t))
prior = sorted(set(edges)); need = {g for e in edges for g in e}
tgt_of = defaultdict(list)
for s, t in prior: tgt_of[s].append(t)

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"
        and (r["timepoint"], r["arm"]) in (("2d", "Sham"), ("2d", "Stroke"))]
sel = [r for r in libs if r["arm"] == "Sham"] + [r for r in libs if r["arm"] == "Stroke"]
NA = sum(1 for r in sel if r["arm"] == "Sham")


def load(row):
    d = os.path.join(DATA, row["gsm"])
    cf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    rows = []; bc = None; first = True
    with gzip.open(os.path.join(d, cf), "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            i = line.find(",")
            if i < 0: continue
            nm = line[:i].strip().strip('"')
            if first:
                bc = line[i + 1:]; first = False; continue
            if nm not in need: continue
            v = np.fromstring(line[i + 1:].replace('"', ''), sep=",")
            if v.size > 100:  # 与 barcode 数一致者
                rows.append((nm, v.astype(np.float32)))
    return dict(genes=[g for g, _ in rows], X=np.vstack([v for _, v in rows]))


print("loading ...")
L = [load(r) for r in sel]
genes = L[0]["genes"]; pos = {g: i for i, g in enumerate(genes)}
gia = {g: i for i, g in enumerate(sorted(genes))}
print("基因数", len(genes), "| 两映射不同的基因数", sum(1 for g in genes if pos[g] != gia[g]))


def dW_map(mapper):
    present = [(s, t) for s, t in prior if s in mapper and t in mapper]
    ia = np.array([mapper[s] for s, _ in present]); ib = np.array([mapper[t] for _, t in present])
    r = np.zeros((len(present), len(L)))
    for j, x in enumerate(L):
        X = x["X"]; n = float(X.shape[1])
        A = X[ia]; B = X[ib]
        sa = A.sum(1, dtype=np.float64); sb = B.sum(1, dtype=np.float64)
        aa = (A * A).sum(1, dtype=np.float64); bb = (B * B).sum(1, dtype=np.float64)
        ab = (A * B).sum(1, dtype=np.float64)
        num = n * ab - sa * sb
        den = np.sqrt((n * aa - sa * sa) * (n * bb - sb * sb))
        with np.errstate(invalid="ignore", divide="ignore"):
            r[:, j] = num / den
        del A, B
    r = np.clip(r, -0.999, 0.999)
    good = np.isfinite(r).all(1)
    z = np.arctanh(r[good])
    dW = z[:, NA:].mean(1) - z[:, :NA].mean(1)
    return [e for e, g in zip(present, good) if g], dW


def rank(mapper, tag):
    pres, dW = dW_map(mapper)
    agg = defaultdict(list)
    for (s, t), v in zip(pres, dW):
        agg[s].append(abs(v))
    sc = {tf: float(np.mean(v)) for tf, v in agg.items() if len(v) >= 10}
    top = sorted(sc.items(), key=lambda kv: -kv[1])[:10]
    print(f"\n{tag}: 可算边 {len(pres)}，TF {len(sc)}")
    for i, (tf, v) in enumerate(top, 1):
        print(f"  {i:2}. {tf:10} mean|dW|={v:.4f}  (n_targets={len(agg[tf])})")
    return sc


a = rank(gia, "ASCII 排序位（W2/W3 现行）")
b = rank(pos, "库内载入位（正确）")
common = [t for t in a if t in b]
ra = {t: i for i, t in enumerate(sorted(a, key=lambda x: -a[x]))}
rb = {t: i for i, t in enumerate(sorted(b, key=lambda x: -b[x]))}
from scipy.stats import spearmanr
rho = spearmanr([a[t] for t in common], [b[t] for t in common]).statistic
print(f"\n两映射下 TF 打分的 Spearman ρ = {rho:.3f}  (n={len(common)})")
print("Sox10 名次: ASCII", ra.get("Sox10"), "| 载入位", rb.get("Sox10"))
