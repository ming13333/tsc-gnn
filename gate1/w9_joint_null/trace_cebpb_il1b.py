#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Cebpb→Il1b 符号翻转溯源（队列内 2 d sham vs 14 d stroke，4v4）。

要分开的三件事：
  (1) 残差化：raw Pearson vs n_pc=10 全局 PC 回归（原管线默认，见 rewiring.py）
  (2) 单位：池化细胞 vs 库级（W2c 已知库级 +0.047）
  (3) 组成：全体细胞 vs 仅小胶质

PC 必须从**全基因空间**估，不能只用边端点基因。为控内存：每库抽 2,000 细胞，
PC 载荷取自 4,000 细胞子样本的 SVD，再投到全部抽样细胞上（与全局 PC 同法）。
"""
import os, csv, gzip
import numpy as np
import numpy.linalg as la
from scipy import linalg as spla

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(ROOT, "data", "GSE225948")
LIBTAB = os.path.join(ROOT, "w1_sample_table", "W1_library_table.csv")
NPER = 2000
NPER_SVD = 4000
NPC = 10
SEED = 0

EDGES = [("Cebpb", "Il1b"), ("Jun", "Tnf"), ("Jun", "Fas"),
         ("Egr1", "Ddx5"), ("Myc", "Pmaip1")]

libs = [r for r in csv.DictReader(open(LIBTAB, encoding="utf-8-sig"))
        if r["tissue"] == "brain" and r["age_group"] == "Young"]
A = [r for r in libs if (r["timepoint"], r["arm"]) == ("2d", "Sham")]
B = [r for r in libs if (r["timepoint"], r["arm"]) == ("14d", "Stroke")]

rng = np.random.default_rng(SEED)


def load(row, keep_cells):
    d = os.path.join(DATA, row["gsm"])
    mf = [x for x in os.listdir(d) if x.endswith("metadata.csv.gz")][0]
    cf = [x for x in os.listdir(d) if x.endswith("counts.csv.gz")][0]
    par, sub = {}, {}
    with gzip.open(os.path.join(d, mf), "rt", encoding="utf-8", errors="replace") as fh:
        for m in csv.DictReader(fh):
            par[m[""]] = m.get("parent") or "NA"
            sub[m[""]] = m.get("sub.celltype") or "NA"
    genes, cols, bc, first = [], [], None, True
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
            v = np.fromstring(line[i + 1:].replace('"', ''), sep=",")
            if v.size != len(bc):
                continue
            genes.append(nm)
            cols.append(v.astype(np.float32))
    X = np.vstack(cols)                       # genes × cells（全基因）
    idx = np.sort(rng.choice(X.shape[1], size=min(keep_cells, X.shape[1]), replace=False))
    return dict(gsm=row["gsm"], genes=genes, X=X[:, idx],
                par=np.array([par.get(bc[i], "NA") for i in idx]),
                sub=np.array([sub.get(bc[i], "NA") for i in idx]))


print("loading 8 libraries (all genes, 2,000 cells each) ...")
L = [load(r, NPER) for r in (A + B)]
for m in L:
    print("  ", m["gsm"], m["X"].shape)
genes = L[0]["genes"]
assert all(m["genes"] == genes for m in L), "基因顺序不一致"
gi = {g: i for i, g in enumerate(genes)}
X = np.hstack([m["X"] for m in L])            # genes × cells
PAR = np.concatenate([m["par"] for m in L])
SUB = np.concatenate([m["sub"] for m in L])
ARM = np.concatenate([np.zeros(m["X"].shape[1], int) for m in L[:len(A)]] +
                     [np.ones(m["X"].shape[1], int) for m in L[len(A):]])
LIB = np.concatenate([np.full(m["X"].shape[1], k) for k, m in enumerate(L)])
print(f"pooled X={X.shape}  sham={int((ARM==0).sum())}  stroke14d={int((ARM==1).sum())}")
for a in (0, 1):
    u, c = np.unique(PAR[ARM == a], return_counts=True)
    print("  composition", "sham " if a == 0 else "14d  ", dict(zip(u, c.tolist())))


def corr(u, v):
    u = u - u.mean(); v = v - v.mean()
    du = np.sqrt((u * u).sum()); dv = np.sqrt((v * v).sum())
    return float((u * v).sum() / (du * dv)) if du > 0 and dv > 0 else np.nan


# ── PC 载荷：4,000 细胞子样本 SVD（复刻 rewiring.py 的全局 PC）──
# X 是 genes × cells，故 SVD 的 U 是基因载荷、V 是细胞分数
sel = rng.choice(X.shape[1], size=min(NPER_SVD, X.shape[1]), replace=False)
Xs = X[:, sel].astype(np.float64)
mu = Xs.mean(1, keepdims=True)
U, S, Vt = spla.svd(Xs - mu, full_matrices=False, check_finite=False)
Ld = np.ascontiguousarray(U[:, :NPC])          # genes × n_pc
del U, S, Vt
print(f"SVD done: 子样本 {Xs.shape}, 取 {NPC} 个 PC")
del Xs

# 全部抽样细胞的 PC 分数 = (cells × genes) @ (genes × n_pc)
PC = np.empty((X.shape[1], NPC))
for s in range(0, X.shape[1], 4000):
    blk = X[:, s:s + 4000].astype(np.float64) - mu
    PC[s:s + 4000] = blk.T @ Ld
W = np.column_stack([np.ones(X.shape[1]), PC])
WtW_inv = la.inv(W.T @ W)


def resid(g):
    x = X[gi[g]].astype(np.float64)
    beta = WtW_inv @ (W.T @ x)
    return x - W @ beta


rows = []
for tf, tg in EDGES:
    u_raw = X[gi[tf]].astype(np.float64); v_raw = X[gi[tg]].astype(np.float64)
    u_res, v_res = resid(tf), resid(tg)
    per_lib = [corr(u_raw[LIB == k], v_raw[LIB == k]) for k in range(len(L))]
    per_lib_res = [corr(u_res[LIB == k], v_res[LIB == k]) for k in range(len(L))]
    a0 = corr(u_raw[ARM == 0], v_raw[ARM == 0]); a1 = corr(u_raw[ARM == 1], v_raw[ARM == 1])
    b0 = corr(u_res[ARM == 0], v_res[ARM == 0]); b1 = corr(u_res[ARM == 1], v_res[ARM == 1])
    mg = SUB == "Mg"
    c0 = corr(u_raw[mg & (ARM == 0)], v_raw[mg & (ARM == 0)])
    c1 = corr(u_raw[mg & (ARM == 1)], v_raw[mg & (ARM == 1)])
    d0u, d1u = float((u_raw[ARM == 0] > 0).mean()), float((u_raw[ARM == 1] > 0).mean())
    d0v, d1v = float((v_raw[ARM == 0] > 0).mean()), float((v_raw[ARM == 1] > 0).mean())
    zl = np.arctanh(np.clip(per_lib, -0.999, 0.999))
    dW_lib = float(np.tanh(zl[4:].mean() - zl[:4].mean()))
    rows.append(dict(tf=tf, target=tg,
                     r_raw_sham=round(a0, 4), r_raw_14d=round(a1, 4),
                     dW_raw_pooled=round(a1 - a0, 4),
                     r_res_sham=round(b0, 4), r_res_14d=round(b1, 4),
                     dW_res_pooled=round(b1 - b0, 4),
                     dW_raw_lib=round(dW_lib, 4),
                     dW_raw_mg=round(c1 - c0, 4),
                     det_tf_sham=round(d0u, 4), det_tf_14d=round(d1u, 4),
                     det_tg_sham=round(d0v, 4), det_tg_14d=round(d1v, 4),
                     r_perlib=";".join(f"{x:+.3f}" for x in per_lib),
                     r_perlib_res=";".join(f"{x:+.3f}" for x in per_lib_res)))
    print(f"\n{tf}->{tg}")
    print(f"  池化 raw      sham {a0:+.3f} → 14d {a1:+.3f}   ΔW={a1-a0:+.3f}")
    print(f"  池化 PC残差   sham {b0:+.3f} → 14d {b1:+.3f}   ΔW={b1-b0:+.3f}")
    print(f"  库级 raw ΔW   {dW_lib:+.3f}   (W2c 全细胞口径见正文)")
    print(f"  仅小胶质 raw  ΔW={c1-c0:+.3f}")
    print(f"  逐库 raw r    {', '.join(f'{x:+.3f}' for x in per_lib)}")
    print(f"  逐库 残差 r   {', '.join(f'{x:+.3f}' for x in per_lib_res)}")
    print(f"  检出 sham/14d TF {d0u:.3f}/{d1u:.3f}  靶 {d0v:.3f}/{d1v:.3f}")

out = os.path.join(BASE, "Cebpb_Il1b_trace.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader()
    for r in rows:
        w.writerow(r)
print("\nwritten", out)
