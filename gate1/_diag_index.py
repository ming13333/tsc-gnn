#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""诊断：src 用 ASCII 排序位（W2/W3 现行做法）还是用文件载入位，哪一个才对应真实基因行。"""
import os, csv, gzip, itertools
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "GSE225948")
PRIOR = os.path.join(ROOT, "data", "dorothea", "mouse_dorothea_regulon.tsv")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")

edges = []
for r in csv.DictReader(open(PRIOR, encoding="utf-8"), delimiter="\t"):
    if r["confidence"] in ("A", "B"):
        s, t = r["source"].strip(), r["target"].strip()
        if s and t and s != t: edges.append((s, t))
edges = sorted(set(edges)); need = {g for e in edges for g in e}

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


L = [load(r) for r in sel]
genes = sorted(set.intersection(*[set(x["genes"]) for x in L]))
gi = {g: i for i, g in enumerate(genes)}          # ASCII 排序位（现行做法）
pos = {g: i for i, g in enumerate(L[0]["genes"])}  # 文件载入位
print("lib genes =", len(L[0]["genes"]), "intersection =", len(genes))
diff = sum(1 for g in genes if gi[g] != pos[g])
print("两种映射不一致的基因数 =", diff, "/", len(genes))

present = [(s, t) for s, t in edges if s in gi and t in gi]
E = len(present)
print("edges with both genes present =", E)


def stats(x, stratum):
    m = x["sub"] == "EC1" if stratum == "EC1" else np.ones_like(x["par"], bool)
    n = int(m.sum()); Xs = x["X"][:, m]
    return dict(n=float(n), sx=Xs.sum(1, dtype=np.float64),
                sxx=(Xs * Xs).sum(1, dtype=np.float64),
                det=(Xs > 0).sum(1) / n, Xs=Xs)


def run(stratum, mapper, tag):
    sts = [stats(x, stratum) for x in L]
    ok = np.ones(E, bool)
    for s in sts:
        ok &= (s["det"][[mapper[s0] for s0, _ in present]] >= 0.01) & \
              (s["det"][[mapper[t0] for _, t0 in present]] >= 0.01)
    ia = np.array([mapper[s0] for s0, _ in present])[ok]
    ib = np.array([mapper[t0] for _, t0 in present])[ok]
    r = np.zeros((int(ok.sum()), len(sts)))
    for j, s in enumerate(sts):
        Xc = s["Xs"]
        a = Xc[ia]; b = Xc[ib]
        n = s["n"]
        aa = (a * a).sum(1, dtype=np.float64); bb = (b * b).sum(1, dtype=np.float64)
        sa = a.sum(1, dtype=np.float64); sb = b.sum(1, dtype=np.float64)
        ab = (a * b).sum(1, dtype=np.float64)
        num = n * ab - sa * sb
        den = np.sqrt((n * aa - sa * sa) * (n * bb - sb * sb))
        with np.errstate(invalid="ignore", divide="ignore"):
            r[:, j] = num / den
    r = np.clip(r, -0.999, 0.999)
    r = r[np.isfinite(r).all(1)]
    z = np.arctanh(r); tot = z.sum(1)
    pairs = list(itertools.combinations(range(len(sts)), NA))
    M = np.array([[1 if i in c else 0 for i in range(len(sts))] for c in pairs])
    dW = (tot[:, None] - 2 * (z @ M.T)) / NA
    p = (np.abs(dW) >= np.abs(z[:, NA:].mean(1) - z[:, :NA].mean(1))[:, None] - 1e-12).sum(1) / len(pairs)
    k = int((p <= 2.0 / len(pairs) + 1e-9).sum())
    print(f"{tag:8} {stratum:4} E={r.shape[0]:5} at_floor={k:4} x={k/(r.shape[0]*2/70):.2f}")
    return r.shape[0], k


print("\n=== 对照 ===")
run("EC1", gi, "ASCII位")
run("EC1", pos, "载入位")
run("all", gi, "ASCII位")
run("all", pos, "载入位")

# 逐边核对：真实基因行直接算，与两种映射比
mask = L[0]["sub"] == "EC1"
X0 = L[0]["X"]
def rrow(i, j):
    a = X0[i][mask].astype(np.float64); b = X0[j][mask].astype(np.float64)
    if a.std() == 0 or b.std() == 0: return float("nan")
    return float(np.corrcoef(a, b)[0, 1])
print("\n逐边抽检（library 1, EC1）：")
for (s, t) in [("Sox10", "Plp1"), ("Cebpb", "Il1b"), ("Stat3", "Gfap"), ("Sox10", "Sox2")]:
    if s in pos and t in pos:
        print(f"  {s}->{t}: 真实={rrow(pos[s], pos[t]):+.4f} | ASCII位={rrow(gi[s], gi[t]):+.4f}")
